"""Prepare a held-out local TRSAv1 panel without accessing model predictions or test files."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re

from robustness.common import LABELS, read_rows, rng, sha256, write_json, write_rows
from robustness.leakage import fingerprint
from robustness.noise import ASCII, TOKEN
from robustness.transfer import NEG, lower, recase
from scripts.phase2_sources import candidates, exclusions
from scripts.prepare_transfer import SPELLINGS, analyze, external_rows, independent

ROOT = Path("results/phase2b_v2")
SOURCE = "TRSAv1_fixed.csv"
SELECTION = "external-v2-20261222"
RARE = ("delete", "insert", "repeat")


def size_from_pilot(path):
    with path.open(encoding="utf8", newline="") as f:
        match, = [r for r in csv.DictReader(f) if r["cohort"] == "pilot"
                  and float(r["effect"]) == .02 and float(r["power"]) == .90
                  and float(r["variance_factor"]) == 1.25 and float(r["alpha"]) == .05]
    return int(match["rounded_up_to_three"])


def select_main(groups, n):
    if n < 3 or n % 3:
        raise ValueError("Expected three equal class quotas")
    chosen = []
    for label in LABELS:
        pool = sorted((r for r in groups if r["label"] == label), key=lambda r: fingerprint(r["text"]))
        if len(pool) < n//3:
            raise ValueError(f"Too few distinct groups for {label}")
        rng(SELECTION, label).shuffle(pool)
        chosen.extend(pool[:n//3])
    rng(SELECTION, "order").shuffle(chosen)
    return chosen


def edit_type(word, target):
    # The operation describes how the putative source word would become the observed form.
    if (len(word) > len(target) and
            any(target[:i]+target[i]+target[i:] == word for i in range(len(target)))):
        return "repeat"
    if len(word) == len(target)+1 and any(word[:i]+word[i+1:] == target for i in range(1, len(word)-1)):
        return "insert"
    if len(target) == len(word)+1 and any(target[:i]+target[i+1:] == word for i in range(1, len(target)-1)):
        return "delete"


def rare_options(path, blocked):
    # Fixed targets from the pre-existing screen. No model outputs, training frequencies
    # or consensus judgments are used to define the diagnostic strata.
    targets = {w for w in SPELLINGS.values() if len(w) >= 4}
    deleted = defaultdict(set)
    for target in targets:
        for i in range(1, len(target)-1):
            deleted[target[:i]+target[i+1:]].add(target)
    options, conflicts = {}, set()
    for t, label in external_rows(path):
        matches = []
        for m in TOKEN.finditer(t):
            word = lower(m[0])
            if not word.isalpha() or not 3 <= len(word) <= 19 or word in targets:
                continue
            possible = deleted.get(word, set()) | {word[:i]+word[i+1:] for i in range(len(word))
                                                    if word[:i]+word[i+1:] in targets}
            if len(possible) == 1:
                target, = possible
                kind = edit_type(word, target)
                if kind:
                    matches.append((m, target, kind))
        if len(matches) != 1:
            continue
        match, target, kind = matches[0]
        new = t[:match.start()] + recase(match[0], target) + t[match.end():]
        key = fingerprint(t)
        if key in blocked or fingerprint(new) in blocked or t == new:
            continue
        if key in options and options[key]["label"] != label:
            conflicts.add(key)
        options.setdefault(key, dict(text=t, corrected=new, label=label, kind=kind))
    return [options[k] for k in sorted(options) if k not in conflicts]


def check_edits(items, valid):
    filtered = []
    for r in items:
        diff = [(lower(x), lower(y)) for x, y in
                zip(TOKEN.findall(r["text"]), TOKEN.findall(r["corrected"]), strict=True) if x != y]
        if len(diff) != 1:
            continue
        word, target = diff[0]
        if word in valid or target not in valid or NEG.search(word) or NEG.search(target):
            continue
        filtered.append(r)
    return filtered


def safe(rows):
    # Keep digit sequences resembling phone numbers and link fragments out of forms.
    return [r for r in rows if not re.search(r"(?:\d[\s.()+-]*){7,}|\.(?:com|net|org|tr)\b", r["text"], re.I)]


def pack(rows, role):
    return [dict(r, row_id=fingerprint(r["text"]), group_id=fingerprint(r["text"]), role=role) for r in rows]


def prepare(folder, dest, planning, packages=None):
    if (dest/"manifest.json").exists():
        raise ValueError("Panel already prepared. Do not silently replace review assignments.")
    source = folder/SOURCE
    base, blocked = exclusions(folder, Path("data/fsmtsad_v2"), Path("data/transfer_v2"),
                               Path("data/upstream/fsmtsa.csv"))
    pool, _ = candidates(source, blocked)
    filtered = independent(safe(pool), base)
    count = size_from_pilot(planning)
    main = pack(select_main(filtered, count), "main")
    print("Main groups", len(main), "out of", len(filtered), flush=True)
    extra_base = [r[k] for r in main for k in ("text", "corrected")]
    blocked.update(map(fingerprint, extra_base))
    options = safe(rare_options(source, blocked))
    print("Additional potential edits", len(options), flush=True)
    vocabulary = {lower(t) for r in options for x, y in
                  zip(TOKEN.findall(r["text"]), TOKEN.findall(r["corrected"]), strict=True)
                  if x != y for t in (x, y)}
    _, valid = analyze(vocabulary, packages)
    options = check_edits(options, valid)
    print("After morphological screening", Counter(r["kind"] for r in options), flush=True)
    rare = independent(options, base+extra_base)
    extra = []
    for kind in RARE:
        pool = [r for r in rare if r["kind"] == kind]
        rng(SELECTION, kind).shuffle(pool)
        extra.extend(pool[:20])
    extra = pack(extra, "diagnostic")
    # A simple random audit of the source-labelled main panel, plus separate rare forms.
    audit = rng(SELECTION, "audit").sample(main, min(120, count)) + extra
    if len({r["row_id"] for r in main+extra}) != len(main)+len(extra):
        raise ValueError("Duplicate panel keys")
    for name, items in (("main", main), ("diagnostic", extra), ("audit", audit)):
        write_rows(dest/f"{name}.jsonl", items)
    info = dict(version=SELECTION, diagnostic_screen="morph-v2", source=sha256(source), planning=sha256(planning),
                counts=Counter(r["label"] for r in main), main=len(main), main_available=len(filtered),
                ascii_only=sum(r["text"].translate(ASCII) == r["corrected"].translate(ASCII) for r in main),
                diagnostic=Counter(r["kind"] for r in extra), diagnostic_available=Counter(r["kind"] for r in rare),
                random_audit=len(audit)-len(extra), review_pairs=len(audit),
                files={name: sha256(dest/name) for name in ("main.jsonl", "diagnostic.jsonl", "audit.jsonl")})
    write_json(dest/"manifest.json", info)
    print(info)


def checked_rows(dest, name):
    meta = json.loads((dest/"manifest.json").read_text(encoding="utf8"))
    if (meta["version"] != SELECTION or meta.get("diagnostic_screen") != "morph-v2"
            or sha256(dest/name) != meta["files"][name]):
        raise ValueError("Changed external data")
    return read_rows(dest/name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT)
    ap.add_argument("--morph-packages", type=Path)
    ap.add_argument("--planning", type=Path, default=Path("results/phase2a/statistics/power.csv"))
    args = ap.parse_args()
    prepare(args.folder, args.out, args.planning, args.morph_packages)
