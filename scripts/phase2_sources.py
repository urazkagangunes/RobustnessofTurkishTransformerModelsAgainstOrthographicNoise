"""Count potential external material. No sample, raw reviews or labels are exported."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from robustness.common import LABELS, read_rows, sha256, verify_files, write_csv, write_json
from robustness.leakage import fingerprint
from robustness.noise import ASCII
from robustness.transfer import check_bundle
from scripts.prepare_transfer import external_rows, independent, propose

FILES = ("TRSAv1_fixed", "beyazperde_sentiment", "HUMIRSentimentDatasets",
         "Turkish_twitter_combined", "reviews_combined", "tr_polarity_combined",
         "combined_dataset", "TRSAv1", "combined_sentiment")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        if [v.lower() for v in next(reader)] != ["review", "score"]:
            raise ValueError(f"Unexpected columns: {path.name}")
        for row in reader:
            if len(row) != 2:
                yield "", "invalid"
            else:
                yield row[0].strip(), row[1].strip().lower()


def candidates(path, blocked):
    pools = defaultdict(set)
    options = {}
    n = hits = collisions = 0
    for text, label in external_rows(path):
        n += 1
        edited = propose(text)
        if edited == text:
            continue
        hits += 1
        key = fingerprint(text)
        if key in blocked or fingerprint(edited) in blocked:
            collisions += 1
            continue
        pools[key].add(label)
        options.setdefault(key, dict(text=text, corrected=edited, label=label))
    keep = [options[k] for k in sorted(pools) if len(pools[k]) == 1]
    return keep, dict(eligible=n, spelling_hits=hits, blocked_hits=collisions,
                      conflicting_keys=sum(len(v) > 1 for v in pools.values()),
                      unique_candidates=len(keep))


def exclusions(folder, data, bundle, source):
    manifest = verify_files(data, "train.jsonl", "reserved.jsonl")
    meta = check_bundle(data, bundle)
    if (sha256(source) != manifest["input_sha256"] or
            sha256(folder/"combined_sentiment.csv") != meta["dev_sha256"] or
            sha256(folder/"TRSAv1_fixed.csv") != meta["external_source_sha256"]):
        raise ValueError("Source identity differs from the v2 pilot")
    # The entire unsplit original corpus is used only for overlap checks.
    with source.open(encoding="utf-8-sig", newline="") as f:
        base = [row["Sentence"] for row in csv.DictReader(f)]
    prior = [r[k] for name in ("dev", "external") for r in read_rows(bundle/f"{name}.jsonl")
             for k in ("text", "corrected")]
    prior += [t for t, _ in rows(folder/"combined_sentiment.csv") if t]
    blocked = {fingerprint(t) for t in base + prior} | set(read_rows(data/"reserved.jsonl"))
    for path in bundle.glob("*-4[234].jsonl"):
        blocked.update(fingerprint(r["text"]) for r in read_rows(path))
    for name in ("matched", "morph"):
        for r in read_rows(bundle/f"{name}.jsonl"):
            blocked.update(fingerprint(t) for t in r["probes"].values())
    return base + prior, blocked


def audit(folder, out, data, bundle, source):
    base, blocked = exclusions(folder, data, bundle, source)
    totals, docs, hits, inventory = [], {}, {}, {}
    for name in FILES:
        path = folder / (name + ".csv")
        inventory[name] = sha256(path)
        counts, keys = Counter(), set()
        for t, label in rows(path):
            counts[label if t and label in LABELS else "invalid"] += 1
            if t:
                keys.add(fingerprint(t))
        docs[name] = keys
        groups, stats = candidates(path, blocked)
        hits[name] = {fingerprint(r["text"]) for r in groups}
        print(name, sum(counts.values()), stats, flush=True)
        totals.append(dict(source=name, rows=sum(counts.values()), unique=len(keys),
                           **{label: counts[label] for label in (*LABELS, "invalid")},
                           prior_keys=len(keys & blocked), **stats))
    overlaps = [dict(left=a, right=b, common_keys=len(docs[a] & docs[b]),
                     common_candidates=len(hits[a] & hits[b])) for a, b in combinations(FILES, 2)]
    write_csv(out/"overlap.csv", list(overlaps[0]), overlaps)
    write_csv(out/"inventory.csv", list(totals[0]), totals)
    write_json(out/"sources.json", dict(inputs=inventory, manifest=sha256(data/"manifest.json"),
                                        transfer=sha256(bundle/"manifest.json")))
    del docs
    report = []
    for row in totals:
        name = row["source"]
        if name in ("combined_sentiment", "TRSAv1"):
            continue
        groups, _ = candidates(folder/(name+".csv"), blocked)
        # One representative per near-duplicate component. Results from different
        # files are alternatives, never add them together.
        kept = independent(groups, base) if groups else []
        labels = Counter(r["label"] for r in kept)
        only_ascii = sum(r["text"].translate(ASCII) == r["corrected"].translate(ASCII) for r in kept)
        stats = dict(source=name, families=len(kept), **{k: labels[k] for k in LABELS},
                     ascii_only=only_ascii, other=len(kept)-only_ascii,
                     balanced_ceiling=3*min(labels[k] for k in LABELS))
        print(stats, flush=True)
        report.append(stats)
        write_csv(out/"capacity.csv", list(stats), report)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("results/phase2a/sources"))
    ap.add_argument("--data", type=Path, default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle", type=Path, default=Path("data/transfer_v2"))
    ap.add_argument("--source", type=Path, default=Path("data/upstream/fsmtsa.csv"))
    a = ap.parse_args()
    audit(a.folder, a.out, a.data, a.bundle, a.source)
