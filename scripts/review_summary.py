"""Secondary analyses for the two-reviewer external panel. No model fitting."""
from collections import Counter

import numpy as np

from robustness.common import LABELS
from scripts.score_transfer import scores
from scripts.summarize_transfer import comparison


def agreement_intervals(pair_tables, n_boot):
    """Resample whole reviews, keeping both versions and both raters together."""
    gen = np.random.default_rng(20261222)
    n = len(pair_tables)
    draws = []
    for start in range(0, n_boot, 128):
        picks = gen.integers(0, n, size=(min(n_boot - start, 128), n))
        tables = pair_tables[picks].sum(axis=1)
        total = tables.sum(axis=(1, 2))
        obs = tables.trace(axis1=1, axis2=2) / total
        exp = (tables.sum(axis=1) * tables.sum(axis=2)).sum(axis=1) / total**2
        kappa = np.divide(obs-exp, 1-exp, out=np.full_like(obs, np.nan), where=exp < 1)
        draws.append(np.column_stack([obs, kappa]))
    a, k = np.vstack(draws).T
    valid = k[np.isfinite(k)]
    return dict(bootstrap=n_boot, seed=20261222, groups=n,
                agreement_ci=np.quantile(a, [.025, .975]).tolist(),
                kappa_ci=np.quantile(valid, [.025, .975]).tolist() if valid.size else None,
                kappa_valid=len(valid))


def review_profile(rows, outcomes, n_boot=10000):
    labels = (*LABELS, "uncertain")
    ids = [r["row_id"] for r in rows]
    if len(set(ids)) != len(rows) or ids != [d["row_id"] for d in outcomes]:
        raise ValueError("Expected unique external reviews in source order")
    tables = np.zeros((len(rows), 2, 4, 4), dtype=int)
    selected = np.zeros((3, 3), dtype=int)
    within = Counter()
    for i, (src, outcome) in enumerate(zip(rows, outcomes)):
        a, b = outcome["decisions"]
        for j in range(2):
            tables[i, j, labels.index(a[j]), labels.index(b[j])] = 1
        for name, votes in (("A", a), ("B", b)):
            if votes[0] != votes[1]:
                within[name] += 1
        if outcome["status"] == "preserved":
            selected[LABELS.index(src["label"]), LABELS.index(outcome["consensus"])] += 1
    combined = tables.sum(axis=(0, 1))
    neutral = labels.index("neutral")
    return dict(labels=labels, by_version=tables.sum(axis=0).tolist(),
                confusion=combined.tolist(), different_within={k: within[k] for k in ("A", "B")},
                differences_with_neutral=int(combined[neutral].sum() + combined[:, neutral].sum()
                                              - 2 * combined[neutral, neutral]),
                selected_source_by_consensus=selected.tolist(),
                intervals=agreement_intervals(tables.sum(axis=1), n_boot))


def matched_scores(model, runs, reference, n_boot=10000):
    """Keep predictions and review IDs fixed, change only the reference labels."""
    summary, contrasts = [], []
    for arm, by_seed in runs.items():
        seed_ids = sorted(by_seed)
        for view, field in (("raw", "pred"), ("corrected", "base")):
            metrics = []
            for seed in seed_ids:
                run = by_seed[seed]
                metrics.append(scores(np.array([r["truth"] for r in run]),
                                      np.array([r[field] for r in run])))
            summary.append(dict(model=model, arm=arm, reference=reference, view=view,
                                seeds=" ".join(map(str, seed_ids)), n=len(by_seed[seed_ids[0]]),
                                **dict(zip(("macro_f1", "accuracy", *LABELS),
                                           np.mean(metrics, axis=0).tolist()))))
    if "C" in runs and "B" in runs:
        common = sorted(runs["C"].keys() & runs["B"].keys())
        if common:
            c, b = ([runs[arm][s] for s in common] for arm in ("C", "B"))
            for adjust in (False, True):
                contrasts.append(dict(model=model, reference=reference, contrast="C-B",
                                      view="raw_minus_corrected" if adjust else "raw",
                                      seeds=" ".join(map(str, common)),
                                      **comparison(c, b, n_boot=n_boot, adjust_for_base=adjust)))
    return summary, contrasts
