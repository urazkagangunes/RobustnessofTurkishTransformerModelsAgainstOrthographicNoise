"""Paired, group-aware inference and prospective planning using the old pilot only."""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

import numpy as np

from robustness.common import LABELS, read_rows, sha256, write_csv, write_json
from robustness.report import statistics
from scripts.score_probes import MODEL_NAMES, SEEDS
from scripts.seed_metrics import expected_runs, review_panel

CONTRASTS = (("C", "B"), ("B", "A"), ("E", "A"), ("D", "A"), ("guard", "D"), ("G", "guard"))
RNG_SEED = 20261222


def holm(p):
    """Step-down family-wise correction. Return values in the original order."""
    p = np.asarray(p, dtype=float)
    if p.ndim != 1 or not len(p) or not np.all((p >= 0) & (p <= 1)):
        raise ValueError("Invalid family of p-values")
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(p[order]*np.arange(len(p), 0, -1)))
    return adjusted.tolist()


def group_counts(truth, groups, pred):
    """Rows x seeds x conditions. Last column of each confusion matrix is invalid."""
    y = np.asarray(truth)
    p = np.asarray(pred)
    if (not len(y) or y.ndim != 1 or len(groups) != len(y) or p.ndim != 3
            or p.shape[0] != len(y) or not p.size or not np.isin(p, range(4)).all()
            or not np.isin(y, range(3)).all()):
        raise ValueError("Unpaired or invalid predictions")
    _, g = np.unique(groups, return_inverse=True)
    counts = np.zeros((g.max()+1, *p.shape[1:], 3, 4))
    for s, c in np.ndindex(*p.shape[1:]):
        np.add.at(counts[:, s, c], (g, y.astype(int), p[:, s, c].astype(int)), 1)
    return counts


def paired(left, right, draws=10000, seed=RNG_SEED, *, adjust_for_base=False):
    """Pairs stay intact across seeds, perturbations and all texts in each group."""
    if (left.shape != right.shape or left.ndim != 5 or len(left) < 2 or draws < 2 or
            not np.array_equal(left.sum(-1), right.sum(-1))):
        raise ValueError("Incompatible group counts")
    n = len(left)
    a, b = left.reshape(n, -1), right.reshape(n, -1)
    def metric(x):
        scores = statistics(x.reshape(-1, *left.shape[1:]))[..., 0].mean(axis=1)
        if adjust_for_base:
            if scores.shape[1] != 2:
                raise ValueError("Expected paired baseline then raw scores")
            return scores[:, 1] - scores[:, 0]
        return scores.mean(axis=1)
    ta, tb = a.sum(0), b.sum(0)
    delta = float((metric(ta) - metric(tb))[0])
    boot, swaps = np.random.default_rng(seed), np.random.default_rng(seed+1)
    samples, extreme = [], 0
    diff = b - a
    for start in range(0, draws, 128):
        size = min(128, draws-start)
        picks = boot.integers(n, size=(size, n))
        weights = np.zeros((size, n))
        np.add.at(weights, (np.arange(size)[:, None], picks), 1)
        samples.extend(metric(weights @ a) - metric(weights @ b))
        moved = swaps.integers(2, size=(size, n)) @ diff
        null = metric(ta + moved) - metric(tb - moved)
        extreme += int(np.count_nonzero(np.abs(null) >= abs(delta)-1e-12))
    low, high = np.quantile(samples, [.025, .975])
    return dict(delta=delta, low=float(low), high=float(high), se=float(np.std(samples, ddof=1)),
                p=(extreme+1)/(draws+1), groups=n, draws=draws)


def family(counts, draws=10000):
    rows = [dict(contrast=f"{a}-{b}", **paired(counts[a], counts[b], draws))
            for a, b in CONTRASTS if a in counts and b in counts]
    if rows:
        for r, q in zip(rows, holm([r["p"] for r in rows]), strict=True):
            r["p_holm"] = q
    return rows


def required_n(pilot_n, se, effect, power=.9, alpha=.05, design_effect=1):
    """Normal approximation for a future independent paired sample. Units: fractions."""
    if (pilot_n < 2 or se <= 0 or not 0 < effect < 1 or not .5 < power < 1
            or not 0 < alpha < 1 or design_effect < 1):
        raise ValueError("Invalid planning assumptions")
    z = NormalDist().inv_cdf
    return math.ceil(pilot_n*design_effect*(se*(z(1-alpha/2)+z(power))/effect)**2)


def old_panel(out, draws):
    bundle = Path("data/transfer_v2")
    prior = read_rows(bundle/"external.jsonl")
    ids = [r["row_id"] for r in prior]
    review = Path("outputs/dis-denetim-v1/double/decisions.jsonl")
    consensus = review_panel(review)
    if len(set(ids)) != 300 or not consensus.keys() <= set(ids):
        raise ValueError("Different review panel")
    audit = json.loads(Path("results/validation_probes/audit.json").read_text(encoding="utf8"))
    source_y = np.array([LABELS.index(r["label"]) for r in prior])
    groups = np.array([r["group_id"] for r in prior])
    keep = np.array([i in consensus for i in ids])
    selected_y = np.array([consensus[i] for i in ids if i in consensus])
    if len(set(groups)) != 300 or len(selected_y) != 234:
        raise ValueError("Mismatched pilot groups")
    values, contrasts = [], []
    for model in MODEL_NAMES:
        by_arm = defaultdict(dict)
        root = Path("results/tweet_v1" if model == "turkishbertweet" else "results/six_v1")
        for m, arm, seed in sorted(expected_runs(SEEDS)):
            if m != model:
                continue
            path = root/"scores"/f"{m}-{seed}"/f"{arm}.jsonl"
            if sha256(path) != audit["predictions"][f"{m}-{seed}-{arm}"]:
                raise ValueError("Different pilot predictions")
            with path.open(encoding="utf8") as f:
                rows = [json.loads(line) for line in f if '"external/provisional"' in line]
            if ([(r["row_id"], r["group"], r["truth"]) for r in rows] !=
                    list(zip(ids, groups, source_y, strict=True))):
                raise ValueError("Unpaired pilot")
            by_arm[arm][seed] = np.array([[x["pred"], x["base"]] for x in rows])
        for cohort, mask, y in (("pilot", np.ones(300, bool), source_y),
                                ("agreed_source", keep, source_y[keep]),
                                ("agreed_human", keep, selected_y)):
            counts = {}
            for arm, seeds in by_arm.items():
                p = np.stack([seeds[s][mask] for s in SEEDS], axis=1)
                tables = group_counts(y, groups[mask], p)
                raw, corrected = statistics(tables.sum(0))[..., 0].mean(0)
                values.append(dict(model=model, cohort=cohort, n=len(y), arm=arm,
                                   raw=raw, corrected=corrected, raw_minus_corrected=raw-corrected))
                counts[arm] = tables[:, :, :1]
            contrasts.extend(dict(model=model, cohort=cohort, **r) for r in family(counts, draws))
        print("Verified old labels and evaluated", model, flush=True)
    write_csv(out/"references.csv", list(values[0]), values)
    write_csv(out/"contrasts.csv", list(contrasts[0]), contrasts)
    planning = []
    for r in contrasts:
        if r["model"] != "berturk" or r["contrast"] != "C-B":
            continue
        for effect in (.01, .02, .03):
            for power in (.8, .9):
                for penalty in (1, 1.25):
                    n = required_n(r["groups"], r["se"], effect, power, design_effect=penalty)
                    planning.append(dict(cohort=r["cohort"], pilot_groups=r["groups"], pilot_se=r["se"],
                                         effect=effect, power=power, variance_factor=penalty, alpha=.05,
                                         pairs=n, rounded_up_to_three=3*math.ceil(n/3)))
    write_csv(out/"power.csv", list(planning[0]), planning)
    write_json(out/"audit.json", dict(review_sha256=sha256(review), input_sha256=sha256(bundle/"external.jsonl"),
                                     split="external_pilot", groups=len(groups), consensus=len(selected_y),
                                     classes=np.bincount(selected_y, minlength=3).tolist(),
                                     draws=draws, seed=RNG_SEED, tests=len(contrasts)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("results/phase2a/statistics"))
    ap.add_argument("--draws", type=int, default=10000)
    options = ap.parse_args()
    old_panel(options.out, options.draws)
