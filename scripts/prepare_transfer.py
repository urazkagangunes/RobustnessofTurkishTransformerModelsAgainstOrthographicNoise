"""Offline data preparation for the six-arm study. No neural predictions."""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from robustness.common import LABELS, read_rows, rng, sha256, verify_files, write_json, write_rows
from robustness.data import WORD_THRESHOLD, normalized, similar_pairs
from robustness.leakage import fingerprint
from robustness.noise import TOKEN
from robustness.transfer import (Corrector, common_probes, lexicon, lower, morphology_probes,
                                 paired_training, parse_boundaries, protected_change, recase)

# A fixed screen independent of the train-frequency corrector used in D.
# Each proposed edit is provisional until reviewed. No sentiment labels are used here.
SPELLINGS = dict(x.split("/") for x in """
cok/çok guzel/güzel urun/ürün mukemmel/mükemmel degil/değil gercekten/gerçekten
tesekkur/teşekkür tesekkurler/teşekkürler kullanisli/kullanışlı dusunuyorum/düşünüyorum
diger/diğer guven/güven yorumlari/yorumları hizli/hızlı begendim/beğendim kotu/kötü
guzeldi/güzeldi dusunmustum/düşünmüştüm urunu/ürünü super/süper basarili/başarılı
musteri/müşteri icin/için kucuk/küçük fiyatina/fiyatına degilim/değilim saglam/sağlam
gonderim/gönderim aldim/aldım tavsye/tavsiye tavsiyee/tavsiye tavisye/tavsiye
güzl/güzel güzell/güzel güzeel/güzel güzelll/güzel güzeeel/güzel güüzel/güzel
çokkk/çok çook/çok çoook/çok çoookk/çok çooook/çok beğndim/beğendim beğendimm/beğendim
iyii/iyi iyiii/iyi süperr/süper teşekkürlerer/teşekkürler harikaa/harika
""".split())


def external_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        records = csv.reader(stream, delimiter=";")
        if [x.lower() for x in next(records)] != ["review", "score"]:
            raise ValueError("Expected review;score")
        for row in records:
            if len(row) != 2:
                continue
            text, label = row[0].strip(), row[1].strip().lower()
            if label in LABELS and 25 <= len(text) <= 240 and not re.search(r"[@#]|https?://|www\.|\d{6}", text):
                yield text, label


def propose(text):
    return TOKEN.sub(lambda m: recase(m[0], SPELLINGS[lower(m[0])])
                     if lower(m[0]) in SPELLINGS else m[0], text)


def independent(groups, base):
    """Drop near matches to FSMTSAD and earlier sources, keeping one per family."""
    by_key = defaultdict(set)
    for s in base:
        by_key[normalized(s)].add(-1)
    for i, item in enumerate(groups):
        for field in ("text", "corrected"):
            by_key[normalized(item[field])].add(i)
    keys = dict(enumerate(by_key))
    parents = list(range(len(groups)+1))
    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    def merge(a, b):
        ra, rb = sorted((root(a+1), root(b+1)))
        parents[rb] = ra
    owners = []
    for ids in by_key.values():
        owners.append(min(ids))
        for j in ids:
            merge(min(ids), j)
    for width, cutoff in ((3,.5),(4,.5),(0,WORD_THRESHOLD)):
        for i,j in similar_pairs(keys, width, cutoff):
            if owners[i] != owners[j]:
                merge(owners[i], owners[j])
    return [r for i,r in enumerate(groups) if root(i+1) == i+1]


def prepare_external(args, train, reserved):
    corrector = Corrector(lexicon(train))
    dev = []
    for s, _ in external_rows(args.dev):
        corrected = corrector.fix(s)
        if s != corrected:
            dev.append(dict(text=s, corrected=corrected, origin="dev"))
    pool = defaultdict(list)
    for raw, label in external_rows(args.external):
        corrected = propose(raw)
        if raw != corrected:
            pool[label].append(dict(text=raw, corrected=corrected, label=label, origin="external"))
    print("Candidates", len(dev), {k: len(v) for k,v in pool.items()}, flush=True)
    groups = dev[:]
    for label in LABELS:
        rng("external-v1", label).shuffle(pool[label])
        groups.extend(pool[label][:600])
    groups = [g for g in groups if not any(fingerprint(g[k]) in reserved for k in ("text","corrected"))]
    base = (r["text"] for part in ("train", "validation_clean", "test_clean")
            for r in read_rows(args.data / (part + ".jsonl")))
    keep = independent(groups, base)
    counts, classes = Counter(), Counter()
    external, events = [], []
    for g in keep:
        s = g["text"]
        rid = fingerprint(s)
        if g["origin"] == "dev":
            events.append(g)
            counts.update(c[1] for m in TOKEN.finditer(s) if (c := corrector.candidate(lower(m[0]))))
        elif classes[g["label"]] < 100:
            classes[g["label"]] += 1
            external.append(dict(g, row_id=rid, group_id=rid))
    if not counts or len(classes) != 3:
        raise ValueError("Insufficient independent data")
    write_rows(args.out/"dev.jsonl", events)
    write_rows(args.out/"external.jsonl", external)
    print("Development events", counts, "external", classes, flush=True)
    return dict(dev_sha256=sha256(args.dev), external_source_sha256=sha256(args.external),
                dev_pairs=len(events), dev_events=counts, external_labels=classes,
                external_status="screened-provisional", external_count=len(external))


def train_arms(args, train, protected, hist):
    summary = {}
    for seed in (42,43,44):
        arms = {k:[] for k in ("random","empirical","noascii")}
        skips = 0
        for row in train:
            results = paired_training(row, seed, hist)
            if any(fingerprint(v[1]) in protected for v in results.values()):
                skips += 1
                results = {}
            for arm, out in arms.items():
                kind, text, offset = results.get(arm, ("clean", row["text"], None))
                out.append(dict(row_id=row["row_id"], text=text, kind=kind, offset=offset))
        summary[seed] = dict(skipped_collisions=skips)
        for arm, out in arms.items():
            summary[seed][arm] = Counter(r["kind"] for r in out)
            write_rows(args.out/f"{arm}-{seed}.jsonl", out)
        print(seed,summary[seed],flush=True)
    return summary


def analyze(words, packages):
    # The optional morphology directory can belong to a different Python ABI.
    # Keep unrelated packages there out of subsequent model imports.
    if not packages:
        return _analyze(words)
    original_path = sys.path.copy()
    try:
        sys.path.append(str(packages.resolve()))
        return _analyze(words)
    finally:
        sys.path[:] = original_path


def _analyze(words):
    from MorphologicalAnalysis.FsmMorphologicalAnalyzer import FsmMorphologicalAnalyzer
    analyzer = FsmMorphologicalAnalyzer()
    found = {}
    valid = set()
    for w in sorted(words):
        parses = analyzer.morphologicalAnalysis(w)
        if parses.size():
            valid.add(w)
        analyses = []
        for i in range(parses.size()):
            p = parses.getFsmParse(i)
            analyses.append((p.getWord().getName(),p.transitionList(),p.suffixList()))
        if (b := parse_boundaries(analyses,w)):
            found[w] = b
    return found, valid


def prepare(args):
    manifest = verify_files(args.data)
    if manifest["protocol"] != "grouped-v2":
        raise ValueError("Only grouped-v2 is supported")
    if (args.out/"manifest.json").exists():
        raise ValueError("Choose a fresh preparation directory")
    rows = read_rows(args.data/"train.jsonl")
    reserved = set(read_rows(args.data/"reserved.jsonl"))
    meta = prepare_external(args, rows, reserved)
    external = read_rows(args.out/"external.jsonl")
    reserved.update(fingerprint(g[k]) for g in external for k in ("text","corrected"))
    clean = read_rows(args.data/"validation_clean.jsonl")
    corrected = Corrector(lexicon(rows))
    matched = []
    for r in clean:
        if changes := common_probes(r):
            matched.append(dict(row_id=r["row_id"], probes=changes))
            reserved.update(fingerprint(v) for v in changes.values())
    write_rows(args.out/"matched.jsonl",matched)
    words = {lower(m[0]) for r in clean for m in TOKEN.finditer(r["text"])
             if 5 <= len(m[0]) <= 24 and m[0].isalpha()}
    eval_texts = {r["text"] for r in read_rows(args.data/"validation.jsonl")}
    eval_texts.update(v for r in matched for v in r["probes"].values())
    eval_texts.update(g[k] for g in external for k in ("text","corrected"))
    dev = read_rows(args.out/"dev.jsonl")
    eval_texts.update(g["text"] for g in dev)
    rare = {lower(m[0]) for t in eval_texts for m in TOKEN.finditer(t)
            if corrected.candidate(lower(m[0]))}
    print("Morphology",len(words),len(rare),flush=True)
    bounds,valid = analyze(words | rare | {corrected.candidate(w)[0] for w in rare},args.morph_packages)
    probes = []
    for r in clean:
        changes, details = morphology_probes(r,bounds)
        if changes:
            probes.append(dict(row_id=r["row_id"],probes=changes,**details))
            reserved.update(fingerprint(v) for v in changes.values())
    write_rows(args.out/"morph.jsonl",probes)
    extra = {lower(m[0]) for p in probes for t in p["probes"].values()
             for m in TOKEN.finditer(t) if corrected.candidate(lower(m[0]))}
    extra.update(corrected.candidate(w)[0] for w in list(extra))
    extra -= words | rare | {corrected.candidate(w)[0] for w in rare}
    if extra:
        _, more = analyze(extra, args.morph_packages)
        valid.update(more)
    meta["before_filter"] = meta["dev_events"]
    hist = Counter()
    for r in dev:
        for m in TOKEN.finditer(r["text"]):
            w = lower(m[0])
            result = corrected.candidate(w)
            if result and not protected_change(w, result[0], valid):
                hist[result[1]] += 1
    if len(hist) != 4:
        raise ValueError("Missing observed error families")
    meta["dev_events"] = hist
    print("Filtered events", hist, flush=True)
    write_json(args.out/"valid.json",sorted(valid))
    meta.update(matched=len(matched), morph=len(probes),
                negatives=sum("negation" in p["probes"] for p in probes),
                eligible_word_types=len(words), accepted_word_types=len(bounds.keys() & words))
    meta["training"] = train_arms(args, rows, reserved, meta["dev_events"])
    meta["base_manifest"] = sha256(args.data/"manifest.json")
    meta["files"] = {p.name:sha256(p) for p in args.out.iterdir() if p.is_file()}
    write_json(args.out/"manifest.json",meta)
    print("Ready",args.out,meta["matched"],meta["morph"],meta["negatives"],flush=True)


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    ap.add_argument("--out",type=Path,default=Path("data/transfer_v2"))
    ap.add_argument("--dev",type=Path,required=True)
    ap.add_argument("--external",type=Path,required=True)
    ap.add_argument("--morph-packages",type=Path)
    prepare(ap.parse_args())
