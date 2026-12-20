"""Audit actual split contents independently of the prefix join used for grouping."""
import hashlib
import json
from collections import defaultdict
from itertools import combinations

from .common import read_rows, verify_files
from .data import SPLITS, WORD_THRESHOLD, features, normalized
from .noise import CONDITIONS, augment


def matches(left, right, width, threshold):
    # Count ALL shared features via posting lists, without prefix filtering.
    import numpy as np

    index = defaultdict(list)
    sizes = []
    for i, text in enumerate(left):
        pieces = features(text, width)
        sizes.append(len(pieces))
        for piece in pieces:
            index[piece].append(i)
    lengths = np.array(sizes, dtype=np.int32)
    postings = {token: np.asarray(ids, dtype=np.int32) for token, ids in index.items()}
    count = 0
    for text in right:
        pieces = features(text, width)
        hits = [postings[token] for token in pieces if token in postings]
        if hits:
            overlap = np.bincount(np.concatenate(hits), minlength=len(left))
            count += int(np.count_nonzero(overlap / (lengths + len(pieces) - overlap) >= threshold))
    return count


def fingerprint(text):
    return hashlib.sha256(normalized(text).encode("utf-8")).hexdigest()


def check_training(texts, reserved):
    collisions = sum(fingerprint(text) in reserved for text in texts)
    if collisions:
        raise ValueError(f"Training inputs collide with held-out texts: {collisions}")
    return collisions


def check_splits(parts, benchmarks, exposure, threshold):
    group_of = {r["row_id"]: r["group_id"] for rows in parts.values() for r in rows}
    if len(group_of) != sum(map(len, parts.values())):
        raise ValueError("Duplicate row IDs across or inside splits")
    reviewed, developed = set(exposure["reviewed"]), set(exposure["developed"])
    if (reviewed | developed) - group_of.keys():
        raise ValueError("Pilot IDs do not match this corpus")
    prior_groups = {group_of[k] for k in reviewed}
    dev_groups = {group_of[k] for k in developed}
    sets, keys = {}, {}
    for split in SPLITS:
        rows = parts[split]
        keys[split] = [normalized(r["text"]) for r in rows]
        sets[split] = {
            "row_ids": {r["row_id"] for r in rows},
            "groups": {r["group_id"] for r in rows},
            "families": {f for r in rows for f in r["families"]},
            "normalized": set(keys[split]),
            "including_variants": {fingerprint(r["text"]) for r in rows},
        }
        if split == "train":
            continue
        blocked = prior_groups | (dev_groups if split == "test" else set())
        if sets[split]["groups"] & blocked:
            raise ValueError(f"Previously examined groups in {split}")
        base = {r["row_id"]: r for r in rows}
        conditions = defaultdict(set)
        for row in benchmarks[split]:
            clean = base.get(row["row_id"])
            condition = (row["kind"], row["rate"])
            if (not clean or row["split"] != split or clean["group_id"] != row["group_id"]
                    or clean["label"] != row["label"] or condition in conditions[row["row_id"]]
                    or row["example_id"] != f"{row['row_id']}/{row['kind']}/{row['rate']}"
                    or (row["kind"] == "clean" and clean["text"] != row["text"])):
                raise ValueError(f"Variant has invalid source or split in {split}")
            conditions[row["row_id"]].add(condition)
            sets[split]["including_variants"].add(fingerprint(row["text"]))
        if not conditions or any(c != set(CONDITIONS) for c in conditions.values()):
            raise ValueError(f"Incomplete benchmark in {split}")
    report = {}
    for a, b in combinations(SPLITS, 2):
        stats = {field: len(value & sets[b][field]) for field, value in sets[a].items()}
        for name, width, cutoff in (("char4", 4, threshold), ("char3", 3, threshold),
                                    ("words", 0, WORD_THRESHOLD)):
            stats[name] = matches(keys[a], keys[b], width, cutoff)
        if any(stats.values()):
            raise ValueError(f"Cross-split leakage in {a}/{b}: {stats}")
        report[f"{a}_{b}"] = stats
    reserved = sets["validation"]["including_variants"] | sets["test"]["including_variants"]
    seeds = {}
    for seed in (42, 43, 44):
        seeds[str(seed)] = check_training(
            (augment(r["text"], seed, r["row_id"]) for r in parts["train"]), reserved)
    return dict(overlaps=report, augmentation_collisions=seeds,
                pilot_reviewed=len(reviewed), pilot_developed=len(developed),
                pilot_review_groups=len(prior_groups), pilot_development_groups=len(dev_groups),
                pilot_groups_in_test=0, pilot_review_groups_in_validation=0), reserved


def verify(args):
    data = args.data
    manifest = verify_files(data)
    if manifest.get("protocol") != "grouped-v2" or manifest["word_threshold"] != WORD_THRESHOLD:
        raise ValueError("Expected the grouped-v2 protocol")
    parts = {s: read_rows(data / ("train.jsonl" if s == "train" else f"{s}_clean.jsonl")) for s in SPLITS}
    benchmarks = {s: read_rows(data / f"{s}.jsonl") for s in ("validation", "test")}
    exposure = json.loads((data / "pilot_ids.json").read_text(encoding="utf-8"))
    checked, reserved = check_splits(parts, benchmarks, exposure, manifest["near_threshold"])
    if checked != manifest["leakage_check"] or sorted(reserved) != read_rows(data / "reserved.jsonl"):
        raise ValueError("Split audit differs from manifest")
    print(json.dumps(checked, indent=2))
