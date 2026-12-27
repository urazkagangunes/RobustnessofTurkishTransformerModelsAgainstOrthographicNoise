"""Matched, validation-only diagnostics. Raw text and per-item features stay local."""
import argparse
import json
import sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import numpy as np

from robustness import tweet
from robustness.common import LABELS, read_rows, sha256, verify_files, write_csv, write_json
from robustness.noise import KINDS, TOKEN
from robustness.transfer import Corrector, check_bundle, common_probes, lexicon, lower, protected_change
from scripts.prepare_transfer import analyze


def examples(data, bundle):
    manifest = verify_files(data, "train.jsonl", "validation_clean.jsonl")
    meta = check_bundle(data, bundle)
    if manifest["protocol"] != "grouped-v2":
        raise ValueError("Expected the grouped-v2 benchmark")
    original = {r["row_id"]: r for r in read_rows(data / "validation_clean.jsonl")}
    out = []
    for row in read_rows(bundle / "matched.jsonl"):
        r = original[row["row_id"]]
        x, variants = r["text"], row["probes"]
        if common_probes(r) != variants or set(variants) != set(KINDS):
            raise ValueError("Mismatched single-edit panel")
        pos = next(i for i, (a, b) in enumerate(zip(x, variants["ascii"])) if a != b)
        word = next(m for m in TOKEN.finditer(x) if m.start() <= pos < m.end())
        words = [word[0]]
        for kind in KINDS:
            y = variants[kind]
            right = word.end() + len(y) - len(x)
            words.append(y[word.start():right])
            if not words[-1].isalpha() or x[:word.start()] + words[-1] + x[word.end():] != y:
                raise ValueError("More than one word changed")
        out.append(dict(row_id=r["row_id"], group=r["group_id"], truth=LABELS.index(r["label"]),
                        texts=[x] + [variants[k] for k in KINDS], words=words))
    if len(out) != meta["matched"] or len({r["row_id"] for r in out}) != len(out):
        raise ValueError("Missing or duplicate probe")
    return out


def repair_summary(rows, fix):
    """Recovery of the exact pre-perturbation form, not linguistic correctness."""
    summary = []
    clean_changes = sum(fix(r["texts"][0]) != r["texts"][0] for r in rows)
    for j, kind in enumerate(KINDS, 1):
        counts = Counter()
        for r in rows:
            before, changed = r["words"][0], r["words"][j]
            restored = fix(changed)
            counts["attempts"] += restored != changed
            counts["recovered"] += restored == before
            counts["wrong_change"] += restored not in (changed, before)
            counts["sentence_recovered"] += fix(r["texts"][j]) == r["texts"][0]
        tried, good = counts["attempts"], counts["recovered"]
        summary.append(dict(kind=kind, n=len(rows), **counts,
                            coverage=tried/len(rows), recovery=good/len(rows),
                            precision=good/tried if tried else None,
                            clean_sentence_changes=clean_changes))
    return summary


def shapes(rows, packages):
    # The filtering dictionary in the original benchmark only covers correction
    # candidates. Parse every edited form separately to avoid biased denominators.
    words = {lower(w) for r in rows for w in r["words"]}
    # Restore the active runtime's module path before loading transformers.
    original_path = list(sys.path)
    try:
        _, known = analyze(words, packages)
        if packages:
            sys.path.append(str(packages.resolve()))
        analyzer_version = version("NlpToolkit-MorphologicalAnalysis")
    finally:
        sys.path[:] = original_path
    return np.array([[lower(w) in known for w in r["words"]] for r in rows]), {
        "analyzer": analyzer_version,
        "types": len(words), "recognized": len(known)}


def token_counts(rows, model, folder, max_length):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    texts = [s for r in rows for s in r["texts"]]
    ids = tok(tweet.model_inputs(texts, model), truncation=False, padding=False,
              verbose=False, return_attention_mask=False)["input_ids"]
    lengths = np.array([len(x) for x in ids]).reshape(len(rows), 5)
    # Keep the terminal special token when checking if a right truncation
    # makes the edit invisible. All three encoders are single-sequence models.
    if tok.truncation_side != "right" or tok.num_special_tokens_to_add(pair=False) != 2:
        raise ValueError("Expected right truncation with two boundary tokens")
    clipped = [x[:max_length-1] + x[-1:] if len(x) > max_length else x for x in ids]
    indistinct = np.array([[clipped[i] == clipped[i+j] for j in range(1, 5)]
                           for i in range(0, len(clipped), 5)])
    return lengths, indistinct


def save_table(out, name, rows):
    if not rows:
        raise ValueError("Empty output: " + name)
    write_csv(out / name, list(rows[0]), rows)


def prepare(args):
    rows = examples(args.data, args.bundle)
    known, details = shapes(rows, args.morph_packages)
    correction = Corrector(lexicon(read_rows(args.data / "train.jsonl")))
    valid = set(json.loads((args.bundle / "valid.json").read_text(encoding="utf-8")))
    def guard(s):
        return correction.fix(s, lambda x, y: protected_change(x, y, valid))
    repairs = [dict(arm=a, **r) for a, fun in (("D", correction.fix), ("guard", guard))
               for r in repair_summary(rows, fun)]
    save_table(args.out, "restoration.csv", repairs)
    features = {"known": known, "row_ids": np.array([r["row_id"] for r in rows])}
    tokenizer_rows, digests = [], {}
    for model in args.models:
        folder = args.checkpoints / model
        if model == tweet.NAME:
            tweet.verify_base(folder)
        limit = tweet.MAX_LENGTH if model == tweet.NAME else 256
        lengths, invisible = token_counts(rows, model, folder, limit)
        features[model] = lengths
        features[model + "_invisible"] = invisible
        digests[model] = {p.name: sha256(p) for p in sorted(folder.iterdir())
                          if p.suffix in (".json", ".txt")}
        for j, k in enumerate(KINDS, 1):
            tokenizer_rows.append(dict(model=model, kind=k, n=len(rows), limit=limit,
                                       longer=int((lengths[:, j] > lengths[:, 0]).sum()),
                                       shorter=int((lengths[:, j] < lengths[:, 0]).sum()),
                                       unseen_edit=int(invisible[:, j-1].sum()),
                                       truncated_original=int((lengths[:, 0] > limit).sum()),
                                       truncated_variant=int((lengths[:, j] > limit).sum()),
                                       truncated_any=int((lengths.max(axis=1) > limit).sum())))
    save_table(args.out, "tokenization.csv", tokenizer_rows)
    features["unclipped"] = np.logical_and.reduce([
        features[m].max(axis=1) <= (tweet.MAX_LENGTH if m == tweet.NAME else 256)
        for m in args.models])
    np.savez_compressed(args.out / "features.npz", **features)
    write_json(args.out / "features.json", dict(
        split="validation", n=len(rows), groups=len({r["group"] for r in rows}),
        order=["original", *KINDS], models=args.models, tokenizer_files=digests,
        untruncated=int(features["unclipped"].sum()), morphology=details,
        bundle=sha256(args.bundle / "manifest.json"), features=sha256(args.out / "features.npz")))
    print("Prepared", len(rows), "reviews,", features["unclipped"].sum(), "without truncation.")


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle", type=Path, default=Path("data/transfer_v2"))
    ap.add_argument("--out", type=Path, default=Path("results/validation_probes"))
    ap.add_argument("--checkpoints", type=Path, default=Path("data/checkpoints"))
    ap.add_argument("--models", nargs="+", choices=["berturk", "electra", tweet.NAME],
                    default=["berturk", "electra", tweet.NAME])
    ap.add_argument("--morph-packages", type=Path)
    return ap


if __name__ == "__main__":
    prepare(parser().parse_args())
