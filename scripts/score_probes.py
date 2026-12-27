"""Score fixed single-character probes using saved validation predictions only."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from robustness.common import sha256, write_json
from robustness.noise import KINDS
from robustness import tweet
from scripts.validation_probes import examples, save_table

ARMS = ("A", "B", "C", "D", "E", "guard", "G")
MODEL_NAMES = ("berturk", "electra", "char-svm", tweet.NAME)
SEEDS = (42, 43, 44)


def load_predictions(meta_path, rows, bundle_sha):
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    model, seed, arm = (meta[k] for k in ("encoder", "seed", "arm"))
    if (model not in MODEL_NAMES or arm not in ARMS or seed not in SEEDS
            or meta_path.name != f"{arm}.meta.json" or meta_path.parent.name != f"{model}-{seed}"
            or meta.get("split") != "validation" or meta.get("bundle") != bundle_sha):
        raise ValueError(f"Wrong run, panel or split: {meta_path}")
    path = meta_path.with_name(arm + ".jsonl")
    if sha256(path) != meta["predictions_sha256"]:
        raise ValueError(f"Modified predictions: {path}")
    by_kind = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for line in f:
            if '"matched/' in line:
                r = json.loads(line)
                by_kind[r["panel"]].append(r)
    baseline = None
    variants = []
    keys = [(r["row_id"], r["group"], r["truth"]) for r in rows]
    for k in KINDS:
        panel = by_kind["matched/" + k]
        if [(r["row_id"], r["group"], r["truth"]) for r in panel] != keys:
            raise ValueError(f"Unpaired {k}: {path}")
        original = [r["base"] for r in panel]
        if baseline is not None and original != baseline:
            raise ValueError("Inconsistent clean prediction across perturbations")
        baseline = original
        variants.append([r["pred"] for r in panel])
    predictions = np.array([baseline, *variants]).T
    if not np.isin(predictions, [0, 1, 2]).all():
        raise ValueError("Invalid class")
    return (model, arm, seed), predictions, meta["predictions_sha256"]


def robust_metrics(y, p):
    """p has shape [review, 5]. Count failures per review, including the original."""
    correct = p == y[:, None]
    clean = correct[:, 0]
    robust = correct.all(axis=1)
    flips = (p[:, 1:] != p[:, :1]).any(axis=1)
    return dict(n=len(y), original_accuracy=clean.mean(), mean_variant_accuracy=correct[:, 1:].mean(),
                all_correct=robust.mean(), any_flip=flips.mean(), original_correct=int(clean.sum()),
                lost=int((clean & ~robust).sum()),
                loss_given_correct=float((~robust[clean]).mean()) if clean.any() else None)


def paired_interval(delta, groups, n_boot=10000):
    """Per-source differences already averaged over matched seeds. Resample groups."""
    if len(groups) != len(delta) or not len(groups):
        raise ValueError("Missing or unpaired groups")
    _, index = np.unique(groups, return_inverse=True)
    sums = np.bincount(index, weights=delta)
    sizes = np.bincount(index)
    gen = np.random.default_rng(20261222)
    samples = []
    for start in range(0, n_boot, 256):
        picks = gen.integers(0, len(sizes), (min(n_boot - start, 256), len(sizes)))
        samples.extend(sums[picks].sum(axis=1) / sizes[picks].sum(axis=1))
    lo, hi = np.quantile(samples, [.025, .975])
    return dict(n=len(groups), groups=len(sizes), bootstrap=n_boot,
                delta=float(np.mean(delta)), ci_low=float(lo), ci_high=float(hi))


def breakdown(y, p, features, model):
    correct = p[:, 0] == y
    # Include only sources recognized before editing in the morphology split.
    known = features["known"]
    for j, kind in enumerate(KINDS, 1):
        changed = p[:, 0] != p[:, j]
        cats = {"recognized": known[:, 0] & known[:, j],
                "unrecognized": known[:, 0] & ~known[:, j],
                "unknown_original": ~known[:, 0]}
        if model != "char-svm":
            lengths = features[model]
            # Avoid censoring from unequal context limits and token-identical edits.
            mask = features["unclipped"] & ~features[model + "_invisible"][:, j-1]
            cats.update(longer=mask & (lengths[:, j] > lengths[:, 0]),
                        same=mask & (lengths[:, j] == lengths[:, 0]),
                        shorter=mask & (lengths[:, j] < lengths[:, 0]))
        for label, mask in cats.items():
            if not mask.any():
                continue
            orig = correct & mask
            yield dict(kind=kind, category=label, n=int(mask.sum()),
                       flips=int(changed[mask].sum()), flip_rate=changed[mask].mean(),
                       original_correct=int(orig.sum()), harmed=int(changed[orig].sum()),
                       harm_rate=changed[orig].mean() if orig.any() else None)


def run(args):
    rows = examples(args.data, args.bundle)
    y = np.array([r["truth"] for r in rows])
    groups = np.array([r["group"] for r in rows])
    manifest = json.loads((args.out / "features.json").read_text(encoding="utf-8"))
    digest = sha256(args.bundle / "manifest.json")
    npz = args.out / "features.npz"
    if (manifest["split"] != "validation" or manifest["bundle"] != digest
            or manifest["features"] != sha256(npz) or manifest["order"] != ["original", *KINDS]):
        raise ValueError("Invalid feature manifest")
    with np.load(npz, allow_pickle=False) as archive:
        features = {k: archive[k] for k in archive.files}
    if features["row_ids"].tolist() != [r["row_id"] for r in rows]:
        raise ValueError("Probe order changed")
    by_arm = defaultdict(dict)
    metrics, bins, hashes = [], [], {}
    masks = {"all": np.ones(len(rows), dtype=bool), "unclipped": features["unclipped"]}
    for root in args.runs:
        paths = sorted((root / "scores").glob("*/*.meta.json"))
        if not paths:
            raise ValueError(f"No predictions under {root}")
        for path in paths:
            (m, a, s), p, checksum = load_predictions(path, rows, digest)
            if s not in args.seeds:
                continue
            if s in by_arm[m, a]:
                raise ValueError("Repeated run")
            if m != "char-svm" and m not in manifest["models"]:
                raise ValueError(f"Missing tokenizer for {m}")
            hashes[f"{m}-{s}-{a}"] = checksum
            by_arm[m, a][s] = (p == y[:, None]).all(axis=1)
            for panel, mask in masks.items():
                metrics.append(dict(model=m, arm=a, seed=s, panel=panel, **robust_metrics(y[mask], p[mask])))
            if a in ("A", "B", "C"):
                bins.extend(dict(model=m, arm=a, seed=s, **row) for row in breakdown(y, p, features, m))
    save_table(args.out, "robust_scores.csv", metrics)
    save_table(args.out, "subgroups.csv", bins)
    contrasts = []
    comparisons = [((m, a), (m, b)) for m in MODEL_NAMES for a, b in
                   (("B", "A"), ("C", "B"), ("D", "A"), ("G", "A"), ("guard", "D"))]
    comparisons += [((tweet.NAME, a), (m, a)) for a in ARMS for m in ("berturk", "electra")]
    for left, right in comparisons:
        common = sorted(by_arm[left].keys() & by_arm[right].keys())
        if not common:
            continue
        delta = np.mean([by_arm[left][s].astype(float) - by_arm[right][s] for s in common], axis=0)
        for panel, mask in masks.items():
            contrasts.append(dict(left="/".join(left), right="/".join(right),
                                  seeds=" ".join(map(str, common)), panel=panel,
                                  **paired_interval(delta[mask], groups[mask])))
    if contrasts:
        save_table(args.out, "robust_contrasts.csv", contrasts)
    tables = ["robust_scores.csv", "subgroups.csv", "restoration.csv", "tokenization.csv"]
    if contrasts:
        tables.append("robust_contrasts.csv")
    write_json(args.out / "audit.json", dict(features=sha256(args.out / "features.json"),
                                             split="validation", predictions=hashes,
                                             tables={k: sha256(args.out / k) for k in tables},
                                             comparisons=len(contrasts)))
    print("Verified", len(hashes), "prediction files and scored", len(rows), "matched reviews.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle", type=Path, default=Path("data/transfer_v2"))
    ap.add_argument("--out", type=Path, default=Path("results/validation_probes"))
    ap.add_argument("--runs", type=Path, nargs="+", default=[Path("results/six_v1")])
    ap.add_argument("--seeds", type=int, nargs="+", choices=SEEDS, default=SEEDS)
    run(ap.parse_args())
