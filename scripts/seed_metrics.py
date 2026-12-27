"""Recompute grouped-v2 validation metrics from paired predictions, then average seeds."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean, stdev

import numpy as np

from robustness import tweet
from robustness.common import LABELS, read_rows, sha256
from robustness.noise import KINDS, RATES
from scripts.score_probes import ARMS, MODEL_NAMES, SEEDS
from scripts.score_transfer import scores

GRID = tuple(f"grid/{kind}-{rate:02d}" for kind in KINDS for rate in RATES)
EXTERNAL = "external/provisional"
MATCHED = ("original_accuracy", "mean_variant_accuracy", "all_correct", "any_flip", "loss_given_correct")


def expected_runs(seeds):
    """Allow an explicitly requested pilot, but never silently fall back to fewer seeds."""
    if not seeds or len(set(seeds)) != len(seeds) or not set(seeds) <= set(SEEDS):
        raise ValueError("Invalid or duplicate seeds")
    return {(m, a, s) for m in MODEL_NAMES for a in ARMS for s in seeds
            if not (m == "char-svm" and a == "G")}


def indexed_runs(rows, seeds, audit):
    runs = {(r["model"], r["arm"], int(r["seed"])): r for r in rows}
    required = expected_runs(seeds)
    # The historical pilot includes only A and its inference variants for TurkishBERTweet.
    if tuple(seeds) == (42,):
        required -= {(tweet.NAME, arm, 42) for arm in ("B", "C", "E")}
    if len(rows) != len(runs) or not required <= runs.keys() <= expected_runs(seeds):
        raise ValueError(f"Duplicate, missing or unexpected runs. Missing: {sorted(required - runs.keys())}")
    if {f"{m}-{s}-{a}" for m, a, s in runs} != set(audit["predictions"]):
        raise ValueError("Probe scores do not match the prediction audit")
    return runs


def summarize(rows, seeds):
    """Use a separate observation per seed. Never treat the 12 grid cells as replicates."""
    by_seed = {r["seed"]: r for r in rows}
    if len(rows) != len(by_seed) or set(by_seed) != set(seeds):
        raise ValueError("Missing or duplicate seed")
    result = {}
    for key in rows[0]:
        if key in ("model", "arm", "seed"):
            continue
        values = [float(by_seed[s][key]) for s in seeds]
        if not np.isfinite(values).all():
            raise ValueError(f"Invalid score for {key}")
        result[key] = mean(values)
        result[key + "_sd"] = stdev(values) if len(values) > 1 else None
    return result


def review_panel(path):
    decisions = read_rows(path)
    panel = {r["row_id"]: LABELS.index(r["consensus"]) for r in decisions if r["status"] == "preserved"}
    if (len(decisions) != 300 or len({r["row_id"] for r in decisions}) != 300
            or list(panel.values()).count(1) != 11 or len(panel) != 234):
        raise ValueError("Different human review cohort")
    return panel


def review_metrics(items, panel):
    rows = [r for r in items if r["row_id"] in panel]
    if len(rows) != len(panel) or {r["row_id"] for r in rows} != set(panel):
        raise ValueError("Mismatched external reviews")
    refs = {"source": np.array([r["truth"] for r in rows]),
            "consensus": np.array([panel[r["row_id"]] for r in rows])}
    return {f"review_{side}_{label}": scores(y, np.array([r[key] for r in rows]))[0]
            for side, key in (("raw", "pred"), ("corrected", "base"))
            for label, y in refs.items()}


def f1_for_panel(rows):
    return float(scores(np.array([r["truth"] for r in rows]), np.array([r["pred"] for r in rows]))[0])


def validation_metrics(panels, reference, review=None):
    if set(panels) != {"original", *GRID, EXTERNAL}:
        raise ValueError("Incomplete validation grid or external panel")
    for name, rows in panels.items():
        keys = [(r["row_id"], r["group"], r["truth"]) for r in rows]
        if not keys or len({k[0] for k in keys}) != len(keys):
            raise ValueError(f"Empty or duplicate panel: {name}")
        target = EXTERNAL if name == EXTERNAL else "original"
        if reference.setdefault(target, keys) != keys:
            raise ValueError(f"Unpaired validation panel: {name}")
    original = [r["pred"] for r in panels["original"]]
    if any([r["base"] for r in panels[k]] != original for k in GRID):
        raise ValueError("Clean predictions changed across the grid")
    clean = f1_for_panel(panels["original"])
    noisy = mean(f1_for_panel(panels[k]) for k in GRID)
    external = panels[EXTERNAL]
    result = dict(clean_f1=clean, grid_f1=noisy, drop=clean-noisy, external_f1=f1_for_panel(external),
                  corrected_f1=float(scores(np.array([r["truth"] for r in external]),
                                            np.array([r["base"] for r in external]))[0]))
    if review is not None:
        result.update(review_metrics(external, review))
    return result


def calculate(runs, audit, bundle, base: Path, new: Path, seeds, review=None):
    """Build paired, text-free per-seed and aggregate tables for every available arm."""
    reference, by_arm = {}, defaultdict(list)
    per_seed = []
    panel = review_panel(review) if review else None
    for (model, arm, seed), row in sorted(runs.items()):
        root = new if model == tweet.NAME else base
        prefix = root / "scores" / f"{model}-{seed}"
        source = json.loads((prefix / f"{arm}.meta.json").read_text(encoding="utf-8"))
        path = prefix / f"{arm}.jsonl"
        identity = ("encoder", "arm", "seed", "split", "bundle")
        if (tuple(source[k] for k in identity) != (model, arm, seed, "validation", bundle)
                or source["predictions_sha256"] != audit["predictions"][f"{model}-{seed}-{arm}"]
                or source["predictions_sha256"] != sha256(path)):
            raise ValueError(f"Different prediction run: {path}")
        panels = defaultdict(list)
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                r = json.loads(line)
                if r["panel"] in ("original", EXTERNAL) or r["panel"].startswith("grid/"):
                    panels[r["panel"]].append(r)
        metrics = validation_metrics(panels, reference, panel)
        metrics.update({k: float(row[k]) for k in MATCHED})
        record = dict(model=model, arm=arm, seed=seed, **metrics)
        by_arm[model, arm].append(record)
        per_seed.append(record)
    summary = {(m, a): summarize(rows, seeds) for (m, a), rows in by_arm.items()}
    counts = {k: len(v) for k, v in reference.items()}
    return per_seed, summary, counts
