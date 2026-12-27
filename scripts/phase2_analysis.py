"""Evaluate paired inputs. No individual texts are written into the reports."""
from collections import defaultdict
import json
from pathlib import Path
import numpy as np

from robustness.common import LABELS, read_rows, sha256, write_csv, write_json
from robustness.noise import CONDITIONS, KINDS, TOKEN
from robustness.report import load_predictions, statistics, PREDICTION_IDS
from scripts.phase2_stats import family, group_counts, paired, holm
from scripts.score_probes import SEEDS, MODEL_NAMES, robust_metrics, paired_interval, breakdown
from scripts.seed_metrics import GRID, expected_runs


def untruncated(texts):
    """Check all tokenizers before truncation, including their special tokens."""
    from transformers import AutoTokenizer
    from robustness import tweet
    from scripts.phase2_benchmark import model_root
    unique = sorted(set(texts))
    keep = set(unique)
    for m in MODEL_NAMES:
        if m == "char-svm":
            continue
        tok = AutoTokenizer.from_pretrained(model_root(m)/f"{m}-clean-42"/"best", local_files_only=True)
        limit = tweet.MAX_LENGTH if m == tweet.NAME else 256
        for i in range(0, len(unique), 512):
            batch = unique[i:i+512]
            ids = tok(tweet.model_inputs(batch, m), truncation=False, verbose=False)["input_ids"]
            keep.difference_update(t for t, seq in zip(batch, ids, strict=True) if len(seq) > limit)
    return keep


def family_mask(families):
    keep = untruncated(t for variants in families for t in variants)
    return np.array([all(t in keep for t in variants) for variants in families])


def reviewed_subsets(folder, panel, expected):
    """Review is a secondary analysis and cannot remove any main-panel rows."""
    from scripts.phase2_panel import checked_rows
    if not folder.exists():
        return []
    meta = json.loads((folder/"summary.json").read_text(encoding="utf8"))
    file = folder/"decisions.jsonl"
    if (meta["panel_sha256"] != sha256(panel/"audit.jsonl") or meta["decisions_sha256"] != sha256(file)
            or meta["reviewers"] != 2 or len(meta["inputs"]) != 2):
        raise ValueError("Review does not match this panel")
    audited = checked_rows(panel, "audit.jsonl")
    results = read_rows(file)
    index = {}
    for r, d in zip(audited, results, strict=True):
        key = r["role"], r["row_id"]
        if key != (d["role"], d["row_id"]) or key in index:
            raise ValueError("Different review assignments")
        index[key] = (r.get("kind"), d["consensus"] if d["eligible"] else None)
    subsets = []
    for role, kind in (("main", None), ("diagnostic", None), ("diagnostic", "delete"),
                       ("diagnostic", "insert"), ("diagnostic", "repeat")):
        name = "external/"+role
        group = [(i, index[role, r[0]][1]) for i, r in enumerate(expected[name])
                 if (role, r[0]) in index and (not kind or index[role, r[0]][0] == kind)]
        eligible = [(i, LABELS.index(y)) for i, y in group if y is not None]
        ids = np.array([i for i,_ in eligible], dtype=int)
        human = np.array([y for _,y in eligible], dtype=int)
        subsets.append((name, kind or "all", len(group), ids, human))
    return subsets


def review_scores(model, arm, subsets, expected, values):
    for name, kind, n, ids, human in subsets:
        source = np.array([expected[name][i][2] for i in ids])
        for ref, y in (("human", human), ("source", source)):
            f1 = corrected = acc = None
            if len(ids):
                base, p = values[name][ids].transpose(2,0,1)
                acc = float((p == y[:,None]).mean())
                if len(set(y)) == len(LABELS):
                    metrics = describe(y, np.array([expected[name][i][1] for i in ids]), p, base)
                    f1, corrected = metrics["f1"], metrics["base_f1"]
            yield dict(model=model, arm=arm, panel=name, kind=kind, reference=ref, reviewed=n,
                       eligible=len(ids), excluded=n-len(ids), classes=len(set(y)), accuracy=acc,
                       raw_f1=f1, corrected_f1=corrected)


def save(out, name, rows):
    if not rows:
        raise ValueError(f"Empty result: {name}")
    write_csv(out/(name+".csv"), list(rows[0]), rows)


def describe(y, groups, pred, original, mask=None):
    if mask is not None:
        y, groups, pred, original = (v[mask] for v in (y, groups, pred, original))
    if not len(y):
        raise ValueError("No eligible rows")
    def metrics(p):
        return statistics(group_counts(y, groups, p[:, :, None]).sum(0))[:, 0, :]
    values, base = metrics(pred), metrics(original)
    m = values.mean(0)
    return dict(n=len(y), groups=len(set(groups)), f1=m[0], accuracy=m[1],
                negative=m[2], neutral=m[3], positive=m[4],
                sd=float(values[:, 0].std(ddof=1)) if pred.shape[1] > 1 else None,
                base_f1=base[:, 0].mean(), drop=(base[:, 0]-values[:, 0]).mean(),
                flips=float((pred != original).mean()), invalid=int((pred == 3).sum()))


def compare_shared(folder, split, llm_folder, exclusions=None):
    from scripts.phase2_benchmark import families, LLMS, panel_name, SETTINGS
    path = folder/f"{split}.jsonl"
    bench = read_rows(path)
    by_id = families(bench, split)
    refs = [v["clean", 0] for v in by_id.values()]
    common = family_mask([[v[k]["text"] for k in CONDITIONS] for v in by_id.values()])
    groups = np.array([r["group_id"] for r in refs])
    if len(set(groups)) != len(groups):
        raise ValueError("Repeated group in LLM comparison")
    y = np.array([LABELS.index(r["label"]) for r in refs])
    paths = [str(folder/"predictions"/f"{m}-{s}.jsonl") for m in MODEL_NAMES for s in SEEDS]
    missing = {} if exclusions is None else exclusions
    if (not isinstance(missing,dict) or not set(missing).issubset(LLMS)
            or any(v not in ("access","permission","version") for v in missing.values())
            or any((llm_folder/"predictions"/(m+".jsonl")).exists() for m in missing)):
        raise ValueError("Only unavailable LLMs with explicit reasons can be excluded")
    paths += [str(llm_folder/"predictions"/(m+".jsonl")) for m in LLMS if m not in missing]
    runs, sources = load_predictions(paths, {r["example_id"] for r in bench}, sha256(path))
    pinned = json.loads(SETTINGS.read_text(encoding="utf8"))
    omitted = {"bilge-gguf" if m=="bilge" else m for m in missing}
    if set(runs) != (set(MODEL_NAMES) | set(pinned)) - omitted:
        raise ValueError("Unexplained missing or unexpected system")
    for source in sources:
        system = source["system"]
        if source["split"] != split:
            raise ValueError("Split mismatch")
        if system in pinned:
            for k, v in pinned[system].items():
                if k not in source or source[k] != v:
                    raise ValueError(f"Unexpected {system} setting: {k}")
        elif source.get("regime") != "clean" or source.get("projected_sha256") != source["prediction_sha256"]:
            raise ValueError(f"Missing or modified projection for {system}")
    tables, summaries, counts = [], [], {}
    for model, by_seed in runs.items():
        if sorted(by_seed) != (list(SEEDS) if model in MODEL_NAMES else [42]):
            raise ValueError("Missing or unexpected repetition")
        entries = [by_seed[s] for s in sorted(by_seed)]
        before, grid, subset, noisy = None, [], [], []
        for k in CONDITIONS:
            rows = [v[k] for v in by_id.values()]
            p = np.array([[PREDICTION_IDS[run[r["example_id"]]] for run in entries] for r in rows])
            if before is None:
                before = p
            else:
                noisy.append(p)
            result = describe(y, groups, p, before)
            tables.append(dict(system=model, panel=panel_name(rows[0]), **result))
            grid.append(result)
            if common.any():
                subset.append(describe(y, groups, p, before, common)["f1"])
        summaries.append(dict(system=model, sources=len(refs), seeds=len(entries), clean=grid[0]["f1"],
                              noisy=np.mean([r["f1"] for r in grid[1:]]),
                              invalid=sum(r["invalid"] for r in grid), common_n=int(common.sum()),
                              common_clean=subset[0] if subset else None,
                              common_noisy=np.mean(subset[1:]) if subset else None))
        if len(refs) == 300:
            # A deterministic LLM response is shared across the three paired encoder
            # seeds. Replication here only broadcasts the score, never the group count.
            preds = np.stack(noisy, axis=2)
            counts[model] = group_counts(y, groups, np.broadcast_to(preds, (len(y), len(SEEDS), len(noisy))))
    if counts:
        contrasts = [dict(contrast=m+"-berturk", **paired(x, counts["berturk"]))
                     for m,x in counts.items() if m != "berturk"]
        # Keep eight planned comparisons even if a provider is unavailable.
        adjusted = holm([r["p"] for r in contrasts]+[1.0]*len(missing))
        for row,q in zip(contrasts, adjusted[:len(contrasts)], strict=True):
            row["p_holm"] = q
        save(folder, "shared_tests", contrasts)
    save(folder, "comparison", summaries)
    save(folder, "conditions", tables)
    write_json(folder/"comparison_audit.json", dict(split=split, digest=sha256(path), excluded=missing,
               files={f"{r['system']}-{r['seed']}":r["prediction_sha256"] for r in sources}))


def aligned(path, expected):
    values = defaultdict(list)
    with path.open(encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            key = r["panel"]
            if key == "external/provisional":  # Historical panel, used only for the pilot analyses.
                continue
            i = len(values[key])
            if (key not in expected or i >= len(expected[key]) or
                    expected[key][i][:3] != (r["row_id"], r["group"], r["truth"]) or
                    r["pred"] not in range(3) or r["base"] not in range(3)):
                raise ValueError(f"Unpaired predictions in {key}")
            values[key].append((r["base"], r["pred"]))
    if set(values) != set(expected) or any(len(values[k]) != len(v) for k,v in expected.items()):
        raise ValueError("Incomplete paired predictions")
    return {k: np.array(v, dtype=np.int8) for k, v in values.items()}


def probe_features(expected, packages, out):
    from robustness import tweet
    from robustness.transfer import Corrector, lexicon, protected_change
    from scripts.phase2_benchmark import DATA, valid_forms, model_root
    from scripts.validation_probes import shapes, token_counts, repair_summary
    rows = []
    for group in zip(*(expected["matched/"+k] for k in KINDS), strict=True):
        first = group[0]
        if any(row[:4] != first[:4] for row in group):
            raise ValueError("Unmatched probe sources")
        text = first[3]
        variants = [x[4] for x in group]
        pos = next(i for i,(x,y) in enumerate(zip(text, variants[KINDS.index("ascii")])) if x != y)
        word = next(m for m in TOKEN.finditer(text) if m.start() <= pos < m.end())
        words = [word[0]]+[v[word.start():word.end()+len(v)-len(text)] for v in variants]
        rows.append(dict(texts=[text]+variants, words=words))
    features = {"known": shapes(rows, packages)[0], "unclipped": np.ones(len(rows), dtype=bool)}
    for m in MODEL_NAMES:
        if m != "char-svm":
            limit = tweet.MAX_LENGTH if m == tweet.NAME else 256
            lengths, hidden = token_counts(rows, m, model_root(m)/f"{m}-clean-42"/"best", limit)
            features[m], features[m+"_invisible"] = lengths, hidden
            features["unclipped"] &= lengths.max(axis=1) <= limit
    correction = Corrector(lexicon(read_rows(DATA/"train.jsonl")))
    valid = valid_forms({k:v for k,v in expected.items() if k.startswith("matched/")}, packages)
    def guard(text):
        return correction.fix(text, lambda w,t: protected_change(w,t,valid))
    save(out, "restoration", [dict(arm=a, **r) for a,f in (("D", correction.fix), ("guard", guard))
                              for r in repair_summary(rows, f)])
    return features


def region_flips(expected, values):
    for panel, a, b in (("morph","root","suffix"), ("negated","negation","root"),
                        ("negated","negation","suffix")):
        x, z = panel+"/"+a, panel+"/"+b
        if x not in expected or z not in expected:
            continue
        if ([r[:4] for r in expected[x]] != [r[:4] for r in expected[z]]
                or not np.array_equal(values[x][:,:,0],values[z][:,:,0])):
            raise ValueError("Mismatched morphological probes")
        def flips(key):
            v = values[key]
            return (v[:,:,0] != v[:,:,1]).mean(axis=1)
        yield dict(panel=panel, contrast=a+"-"+b,
                   **paired_interval(flips(x)-flips(z), [r[1] for r in expected[x]]))


def analyze_runs(cells, paths, out, split, packages=None):
    expected = {k: v for k,v in cells.items() if not k.startswith("changed/")}
    index = {(m, a, s): path for m, a, s, path in paths}
    if set(index) != expected_runs(SEEDS):
        raise ValueError("Incomplete ablations")
    conditions, tests, robustness, intervals, means, reviewed, seeds = [], [], [], [], [], [], []
    regions, groups_by_feature, adjusted = [], [], []
    if split == "external":
        from scripts.phase2_review import OUT, ROOT
        subsets = reviewed_subsets(OUT/"double", ROOT, expected)
    else:
        features = probe_features(expected, packages, out)
        common = family_mask([[row[4] for row in rows] for rows in
                              zip(*(expected[k] for k in ("original", *GRID)), strict=True)])
    for model in MODEL_NAMES:
        counts, joint, natural = {}, {}, {}
        for arm in sorted({a for m, a, s in index if m == model}):
            seed_values = [aligned(index[model, arm, s], expected) for s in SEEDS]
            values = {k: np.stack([r[k] for r in seed_values], axis=1) for k in expected}
            metrics_by_panel = {}
            for name, rows in expected.items():
                y = np.array([r[2] for r in rows])
                groups = np.array([r[1] for r in rows])
                base, p = values[name].transpose(2,0,1)
                metrics_by_panel[name] = describe(y, groups, p, base)
                conditions.append(dict(model=model, arm=arm, panel=name, **metrics_by_panel[name]))
                if name in ("original", "external/main") or name in GRID:
                    for i,s in enumerate(SEEDS):
                        seeds.append(dict(model=model, arm=arm, panel=name, seed=s,
                                          **describe(y, groups, p[:,i:i+1], base[:,i:i+1])))
                if name.startswith("grid/"):
                    mask = np.array([x != t for *_, x, t in rows])
                    if mask.any():
                        conditions.append(dict(model=model, arm=arm, panel=name.replace("grid/", "changed/"),
                                               **describe(y, groups, p, base, mask)))
            if split == "external":
                reviewed.extend(review_scores(model, arm, subsets, expected, values))
                rows = expected["external/main"]
                natural[arm] = group_counts([r[2] for r in rows], [r[1] for r in rows], values["external/main"])
                counts[arm] = natural[arm][:, :, 1:]
                continue
            regions.extend(dict(model=model, arm=arm, **row) for row in region_flips(expected, values))
            rows = expected["original"]
            if any([r[:3] for r in expected[k]] != [r[:3] for r in rows]
                   or not np.array_equal(values[k][:,:,0], values["original"][:,:,1]) for k in GRID):
                raise ValueError("Grid family or baseline mismatch")
            noisy = np.stack([values[k][:,:,1] for k in GRID], axis=2)
            counts[arm] = group_counts([r[2] for r in rows], [r[1] for r in rows], noisy)
            scores = statistics(counts[arm].sum(0))[...,0].mean(1)
            clean = metrics_by_panel["original"]["f1"]
            detail = dict(model=model, arm=arm, grid_f1=scores.mean(), grid_sd=scores.std(ddof=1),
                          clean_f1=clean, drop=clean-scores.mean(), common_n=None,
                          common_clean=None, common_noisy=None)
            if arm in ("A","B","C","E") and common.any():
                inputs = np.concatenate([values["original"][:,:,1:], noisy], axis=2)
                subset = group_counts(np.array([r[2] for r in rows])[common],
                                      np.array([r[1] for r in rows])[common], inputs[common])
                f1 = statistics(subset.sum(0))[...,0].mean(0)
                detail.update(common_n=int(common.sum()), common_clean=f1[0], common_noisy=f1[1:].mean())
            means.append(detail)
            matched = ["matched/"+k for k in KINDS]
            refs = expected[matched[0]]
            if any([r[:3] for r in expected[k]] != [r[:3] for r in refs] or
                   not np.array_equal(values[k][:,:,0], values[matched[0]][:,:,0]) for k in matched):
                raise ValueError("Invalid matched probes")
            y = np.array([r[2] for r in refs])
            p = np.stack([values[matched[0]][:,:,0]] + [values[k][:,:,1] for k in matched], axis=2)
            joint[arm] = (p == y[:,None,None]).all(2).mean(1)
            for i,s in enumerate(SEEDS):
                robustness.append(dict(model=model, arm=arm, seed=s, **robust_metrics(y,p[:,i,:])))
                groups_by_feature.extend(dict(model=model, arm=arm, seed=s, **row)
                                         for row in breakdown(y,p[:,i,:],features,model))
        if natural:
            adjusted.append(dict(model=model, contrast="(C-B)raw-(C-B)corrected",
                                 **paired(natural["C"], natural["B"], adjust_for_base=True)))
        for a in joint:
            if a != "A":
                intervals.append(dict(model=model, contrast=a+"-A",
                                      **paired_interval(joint[a]-joint["A"], [r[1] for r in refs])))
        # Holm families are per model on the selected panel. External BERTurk
        # C-B is also recorded separately as the single primary comparison.
        tests.extend(dict(model=model, **r) for r in family(counts))
        print(model, split, len(counts), "arms", flush=True)
    save(out, "conditions", conditions)
    save(out, "tests", tests)
    save(out, "seeds", seeds)
    if reviewed:
        save(out, "review", reviewed)
    if adjusted:
        save(out, "adjusted", adjusted)
    if regions:
        save(out, "regions", regions)
    if groups_by_feature:
        save(out, "subgroups", groups_by_feature)
    if means:
        save(out, "grid", means)
        save(out, "joint", robustness)
        save(out, "joint_differences", intervals)
    write_json(out/"audit.json",dict(split=split, files=len(index), arms=len(index)//len(SEEDS),
                                     contrasts=len(tests), review_available=bool(reviewed),
                                     metric="external/main" if split=="external" else "mean_grid_macro_f1"))
