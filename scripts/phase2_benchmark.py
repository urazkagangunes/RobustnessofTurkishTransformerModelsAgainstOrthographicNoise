"""One paired benchmark for held-out evaluation. Default mode replays validation only."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import re
from types import SimpleNamespace

import numpy as np

from robustness import tweet
from robustness.common import LABELS, read_rows, rng, sha256, verify_files, write_json, write_rows
from robustness.llm import classify, http_json
from robustness.noise import CONDITIONS, TOKEN
from robustness.transfer import (Corrector, check_bundle, common_probes, lexicon, load_arm, lower,
                                 morphology_probes)
from scripts.char_transfer import fit, project, vectorizer
from scripts.phase2_panel import ROOT, checked_rows
from scripts.prepare_transfer import analyze
from scripts.run_transfer import verify_run
from scripts.score_probes import MODEL_NAMES, SEEDS
from scripts.score_transfer import ARM, documents, predict, score_model, save_results
from scripts.seed_metrics import expected_runs

DATA, BUNDLE = Path("data/fsmtsad_v2"), Path("data/transfer_v2")
PILOT = Path("results/llm_pilot_v2")
LOCAL = ("bilge", "llama", "deepseek", "gpt-oss")
LLMS = (*LOCAL, "jev")
SETTINGS = Path("protocol/phase2_inference.json")
EXCLUDE = re.compile(r"[@#]|(?:\d[\s().+-]*){7,}|https?://|www\.|\.(com|net|org|tr)\b", re.I)


def panel_name(r):
    return "original" if r["kind"] == "clean" else f"grid/{r['kind']}-{r['rate']:02d}"


def families(rows, split):
    result = defaultdict(dict)
    for r in rows:
        k = r["kind"], r["rate"]
        rid = r["row_id"]
        if (r["split"] != split or r["label"] not in LABELS or k in result[rid]
                or r["example_id"] != f"{rid}/{k[0]}/{k[1]}"):
            raise ValueError("Duplicate, mixed or misidentified input")
        result[rid][k] = r
    if not result:
        raise ValueError("Empty benchmark")
    for variants in result.values():
        if (set(variants) != set(CONDITIONS) or
                len({(r["group_id"], r["label"]) for r in variants.values()}) != 1):
            raise ValueError("Incomplete or inconsistent family")
    return result


def common_sample(rows, split, per_class=100):
    """One independent group per source, assigned without using predictions."""
    pool = list(families(rows, split).values())
    rng("shared-v2", split).shuffle(pool)
    seen, counts, selected = set(), Counter(), []
    for v in pool:
        clean = v["clean", 0]
        group, label = clean["group_id"], clean["label"]
        if (group in seen or counts[label] == per_class
                or any(EXCLUDE.search(r["text"]) for r in v.values())):
            continue
        seen.add(group)
        counts[label] += 1
        selected.extend(v[k] for k in CONDITIONS)
    if any(counts[label] != per_class for label in LABELS):
        raise ValueError("Insufficient independent groups for the planned sample")
    return selected


def heldout_cells(rows, split, packages):
    cells = defaultdict(list)
    by_id = families(rows, split)
    originals = [v["clean", 0] for v in by_id.values()]
    words = {lower(w) for r in originals for w in TOKEN.findall(r["text"])
             if 5 <= len(w) <= 24 and w.isalpha()}
    bounds, _ = analyze(words, packages)
    for r in originals:
        rid, text = r["row_id"], r["text"]
        head = (rid, r["group_id"], LABELS.index(r["label"]), text)
        for k in CONDITIONS:
            row = by_id[rid][k]
            cells[panel_name(row)].append((*head, row["text"]))
            if row["text"] != text:
                cells[panel_name(row).replace("grid/", "changed/")].append((*head, row["text"]))
        for kind, value in common_probes(r).items():
            cells["matched/"+kind].append((*head, value))
        morph, _ = morphology_probes(r, bounds)
        for region, value in morph.items():
            cells["morph/"+region].append((*head, value))
            if "negation" in morph:
                cells["negated/"+region].append((*head, value))
    return dict(cells)


def external_cells():
    result = {}
    for name in ("main", "diagnostic"):
        rows = checked_rows(ROOT, name+".jsonl")
        result["external/"+name] = [(r["row_id"], r["group_id"], LABELS.index(r["label"]),
                                    r["corrected"], r["text"]) for r in rows]
    return result


def valid_forms(cells, packages):
    # A validation-only lookup cannot decide whether previously unseen words are valid.
    lex = Corrector(lexicon(read_rows(DATA/"train.jsonl")))
    words = {lower(w) for panel in cells.values() for *_, x, y in panel for t in (x, y)
             for w in TOKEN.findall(t) if lex.candidate(lower(w))}
    words.update(lex.candidate(w)[0] for w in list(words))
    return analyze(words, packages)[1]


def model_root(m):
    return Path("results/tweet_v1" if m == tweet.NAME else "results/six_v1")


def svm(train, texts, docs):
    vec, size = vectorizer([r["text"] for r in train])
    weights = fit(vec(texts), np.array([LABELS.index(r["label"]) for r in train]), size, 24)
    return dict(zip(docs, np.concatenate([project(vec(docs[i:i+512]), weights).argmax(1)
                                         for i in range(0, len(docs), 512)]).tolist(), strict=True))


def score(cells, out, split, models, packages, signature):
    train = read_rows(DATA/"train.jsonl")
    valid = valid_forms(cells, packages)
    raw, _ = documents(cells, DATA, BUNDLE, False)
    full, maps = documents(cells, DATA, BUNDLE, True, valid_forms=valid)
    for m in models:
        for s in SEEDS:
            for regime, arm in ARM.items():
                dest = out/"scores"/f"{m}-{s}"
                path = model_root(m)/f"{m}-{regime}-{s}"
                meta = dict(encoder=m, seed=s, split=split, regime=regime, benchmark=signature,
                            bundle=sha256(BUNDLE/"manifest.json"))
                tags = [arm]
                if arm == "A":
                    tags += ["D", "guard"] + ([] if m == "char-svm" else ["G"])
                if m != "char-svm":
                    verify_run(path, m, regime, s, DATA, BUNDLE)
                    meta["weights"] = sha256(path/"best/model.safetensors")
                def done(tag):
                    f = dest/(tag+".meta.json")
                    if not f.exists():
                        return False
                    old = json.loads(f.read_text(encoding="utf8"))
                    if (old["arm"] != tag or any(old.get(k) != v for k, v in meta.items())
                            or sha256(dest/(tag+".jsonl")) != old["predictions_sha256"]):
                        raise ValueError("Incompatible partial evaluation")
                    return (dest/(tag+".csv")).exists()
                if all([done(t) for t in tags]):
                    continue
                docs = full if arm == "A" else raw
                if m == "char-svm":
                    texts = ([r["text"] for r in train] if arm == "A" else
                             load_arm(train, regime, s, DATA, BUNDLE)[0])
                    labels = svm(train, texts, docs)
                    for tag in tags:
                        mapping = maps[tag] if tag != arm else maps["raw"]
                        save_results(dest, cells, tag, {x: labels[y] for x,y in mapping.items()}, meta)
                else:
                    logits, lengths = score_model(path/"best", docs, 24, False, encoder=m,
                                                  max_length=tweet.MAX_LENGTH if m == tweet.NAME else 256)
                    for tag, values in predict(arm, logits, lengths, maps):
                        save_results(dest, cells, tag, values, meta)


def cached_predictions(split, out, signature):
    old = split == "validation" and not (out/"scores").exists()
    for m, arm, seed in sorted(expected_runs(SEEDS)):
        root = model_root(m) if old else out
        prefix = root/"scores"/f"{m}-{seed}"
        meta = json.loads((prefix/(arm+".meta.json")).read_text(encoding="utf8"))
        path = prefix/(arm+".jsonl")
        if (tuple(meta[k] for k in ("split", "encoder", "arm", "seed")) != (split, m, arm, seed)
                or meta["bundle"] != sha256(BUNDLE/"manifest.json")
                or not old and meta["benchmark"] != signature or sha256(path) != meta["predictions_sha256"]):
            raise ValueError(f"Prediction file mismatch: {path}")
        yield m, arm, seed, path


def project_shared(sample, paths, dest, split):
    """Map cached A predictions to the exact same 13-condition rows as the LLMs."""
    signature = sha256(dest/f"{split}.jsonl")
    for m, arm, s, path in paths:
        if arm != "A":
            continue
        with path.open(encoding="utf8") as f:
            lookup = {}
            for line in f:
                if '"original"' not in line and '"grid/' not in line:
                    continue
                r = json.loads(line)
                key = r["row_id"], r["panel"]
                if key in lookup:
                    raise ValueError("Duplicate panel key")
                lookup[key] = r
        output = []
        for r in sample:
            ref = lookup[r["row_id"], panel_name(r)]
            if ref["group"] != r["group_id"] or LABELS[ref["truth"]] != r["label"]:
                raise ValueError("Incompatible shared sample")
            output.append(dict(example_id=r["example_id"], prediction=LABELS[ref["pred"]]))
        target = dest/"predictions"/f"{m}-{s}.jsonl"
        write_rows(target, output)
        write_json(target.with_suffix(".meta.json"), dict(system=m, seed=s, split=split,
                   benchmark_sha256=signature, source_sha256=sha256(path), regime="clean",
                   projected_sha256=sha256(target)))


def llm(system, folder, split, allow_online, limit):
    if system == "jev" and not allow_online:
        raise ValueError("No external transmission without explicit authorization")
    key = "bilge-gguf" if system == "bilge" else system
    pinned = json.loads(SETTINGS.read_text(encoding="utf8"))[key]
    if system == "jev" and os.getenv("OPENCODE_API_KEY", "").strip():
        raise ValueError("This comparison uses only the anonymous free provider")
    if system in LOCAL:
        if http_json("http://127.0.0.1:11434/api/version", local=True)["version"] != pinned["ollama_version"]:
            raise ValueError("Local server version differs from the pilot")
        installed = http_json("http://127.0.0.1:11434/api/tags", local=True)["models"]
        if not any(m["name"] == pinned["model"] and m["digest"] == pinned["digest"]
                   and not m.get("remote_host") and not m.get("remote_model") for m in installed):
            raise ValueError("Missing pinned local model")
    classify(SimpleNamespace(system=system, split=split, data=folder, seed=42, limit=limit,
                             model=pinned["model"], bilge_ollama=system == "bilge", ollama_context=1024,
                             ollama_timeout=1200, output=folder/"predictions"/(system+".jsonl")))


def run(args):
    split = args.split
    if split != "validation" and not args.release:
        raise ValueError("Held-out inputs are disabled by default")
    if split != "validation":
        from scripts.phase2_lock import verify
        verify(args.morph_packages)
    out = args.out/split
    check_bundle(DATA, BUNDLE)
    if split == "external":
        if args.action not in ("score", "analyze"):
            raise ValueError("The natural panel is local only")
        verify_files(DATA, "train.jsonl")
        signature = sha256(ROOT/"manifest.json")
        cells = external_cells()
    else:
        name = split+".jsonl"
        verify_files(DATA, "train.jsonl", name)
        signature = sha256(DATA/name)
        rows = read_rows(DATA/name)
        families(rows, split)
        if args.action in ("score", "analyze"):
            cells = heldout_cells(rows, split, args.morph_packages)
    if args.action == "score":
        score(cells, out, split, args.models, args.morph_packages, signature)
    elif args.action == "analyze":
        from scripts.phase2_analysis import analyze_runs
        analyze_runs(cells, cached_predictions(split, out, signature), out, split, args.morph_packages)
    else:
        replay = args.action == "replay"
        if replay and split != "validation":
            raise ValueError("The old pilot only used validation")
        folder = out/("pilot_replay" if replay else "shared")
        if replay:
            from scripts.llm_pilot import PILOT_SHA256, select
            sample = select(rows)
        else:
            sample = common_sample(rows, split)
        if (folder/name).exists() and read_rows(folder/name) != sample:
            raise ValueError("Existing sample differs")
        write_rows(folder/name, sample)
        if replay and sha256(folder/name) != PILOT_SHA256:
            raise ValueError("Wrong historical pilot inputs")
        write_json(folder/"manifest.json", dict(source_sha256=signature, split=split,
                   file_sha256={name:sha256(folder/name)}, rows=len(sample), unique=len({r["text"] for r in sample})))
        if args.action in ("replay", "prepare"):
            project_shared(sample, cached_predictions(split, out, signature), folder, split)
        if args.action == "llm":
            if not args.system or args.limit <= 0:
                raise ValueError("Specify a model and positive request budget")
            llm(args.system, folder, split, args.allow_online, args.limit)
        if args.action in ("replay", "compare"):
            from scripts.phase2_analysis import compare_shared
            exclusions = None
            if not replay and args.exclusions:
                exclusions = json.loads(args.exclusions.read_text(encoding="utf-8-sig"))
            compare_shared(folder, split, PILOT if replay else folder, exclusions)
        print(folder, len(sample), "rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "replay", "score", "analyze", "llm", "compare"))
    parser.add_argument("--split", choices=("validation", "external", "test"), default="validation")
    parser.add_argument("--release", action="store_true", help="Enable a separately authorized held-out run")
    parser.add_argument("--allow-online", action="store_true")
    parser.add_argument("--models", nargs="+", choices=MODEL_NAMES, default=MODEL_NAMES)
    parser.add_argument("--system", choices=LLMS)
    parser.add_argument("--exclusions", type=Path, help="compare only: JSON map of unavailable LLMs to reasons")
    parser.add_argument("--limit", type=int, default=40)
    parser.add_argument("--morph-packages", type=Path)
    parser.add_argument("--out", type=Path, default=Path("results/phase2a/evaluation"))
    run(parser.parse_args())
