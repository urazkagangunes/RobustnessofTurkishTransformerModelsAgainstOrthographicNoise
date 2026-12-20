import csv
import glob
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .common import INVALID, LABELS, read_rows, sha256, write_csv, write_json
from .noise import CONDITIONS, KINDS, RATES


PREDICTION_IDS = {label: idx for idx, label in enumerate((*LABELS, INVALID))}
F1_FIELDS = [f"f1_{label}" for label in LABELS]


def load_predictions(patterns, ids, benchmark_hash):
    paths = set()
    for pattern in patterns:
        matches = glob.glob(pattern)
        if not matches:
            raise ValueError(f"No prediction files match {pattern}")
        paths.update(Path(path).resolve() for path in matches)
    runs = defaultdict(dict)
    metadata_rows = []
    configurations = {}
    for path in sorted(paths):
        meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
        if meta["benchmark_sha256"] != benchmark_hash:
            raise ValueError(f"{path} was produced on a different benchmark")
        entries = read_rows(path)
        entries_by_id = {row["example_id"]: row["prediction"] for row in entries}
        if len(entries_by_id) != len(entries) or entries_by_id.keys() != ids:
            raise ValueError(f"{path} has missing, extra, or duplicate prediction IDs")
        system, seed = meta["system"], meta["seed"]
        config_keys = (
            "provider", "model", "revision", "digest", "response_model", "prompt", "schema",
            "endpoint", "free_only", "authentication",
            "reasoning_effort", "thinking", "assistant_prefill", "max_output_tokens", "regime",
            "num_ctx", "temperature", "quantization", "ollama_version",
            "hub_revision", "local_sha256", "completion_template", "label_scoring",
            "max_length", "epochs", "learning_rate", "batch_size", "gradient_accumulation", "precision",
            "train_sha256", "validation_sha256",
        )
        configuration = {key: meta.get(key) for key in config_keys}
        if configurations.setdefault(system, configuration) != configuration:
            raise ValueError(f"Prediction runs for {system} use different model settings: {path}")
        if seed in runs[system]:
            raise ValueError(f"Duplicate system/seed pair: {system}/{seed}")
        if any(value not in PREDICTION_IDS for value in entries_by_id.values()):
            raise ValueError(f"Unknown prediction label in {path}")
        runs[system][seed] = entries_by_id
        metadata_rows.append(dict(meta, prediction_path=str(path), prediction_sha256=sha256(path)))
    return dict(sorted(runs.items())), metadata_rows


def statistics(counts):
    n_labels = len(LABELS)
    truth_totals = counts.sum(axis=-1)
    predicted_totals = counts[..., :n_labels].sum(axis=-2)
    true_positive = counts[..., :n_labels].diagonal(axis1=-2, axis2=-1)
    denom = truth_totals + predicted_totals
    f1 = np.divide(2 * true_positive, denom, out=np.zeros_like(denom, dtype=float), where=denom > 0)
    return np.concatenate((
        f1.mean(axis=-1, keepdims=True),
        (true_positive.sum(axis=-1) / truth_totals.sum(axis=-1))[..., None],
        f1,
    ), axis=-1)


def interval(samples):
    return tuple(float(x) for x in np.quantile(samples, (0.025, 0.975)))


def audit_results(path, bench_by_id):
    counts = defaultdict(Counter)
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            item = bench_by_id.get(row["example_id"])
            if item is None or not item["edited_words"] or row["example_id"] in seen:
                raise ValueError(f"Unexpected or duplicate audit pair: {row['example_id']}")
            seen.add(row["example_id"])
            pair = (row["label_a"].strip().lower(), row["label_b"].strip().lower())
            if any(label not in (*LABELS, "", "uncertain") for label in pair):
                raise ValueError(f"Unknown review label in {row['example_id']}: {pair}")
            if "" in pair:
                status = "missing"
            elif "uncertain" in pair:
                status = "uncertain"
            else:
                status = "preserved" if pair[0] == pair[1] else "changed"
            counts[item["kind"], item["rate"]][status] += 1
    fields = ("kind", "rate", "preserved", "changed", "uncertain", "missing")
    return fields, [
        dict(kind=kind, rate=rate, **{field: count[field] for field in fields[2:]})
        for (kind, rate), count in sorted(counts.items())
    ]


def make_plot(output, rows, systems):
    from reportlab.graphics import renderSVG
    from reportlab.graphics.charts.lineplots import LinePlot
    from reportlab.graphics.shapes import Drawing, Line, String
    from reportlab.graphics.widgets.markers import makeMarker
    from reportlab.lib import colors

    palette = ["#17618C", "#B05422", "#377D5D", "#7D5AA6", "#A83557",
               "#69502E", "#334155", "#147B7A", "#BB8706", "#CB567E"]
    system_colors = {system: colors.HexColor(palette[i % len(palette)]) for i, system in enumerate(systems)}
    values = {(row["system"], row["kind"], row["rate"]): 100 * row["macro_f1_drop"] for row in rows}
    bounds = min(values.values()), max(values.values())
    y_min, y_max = min(0.0, bounds[0]), max(0.0, bounds[1])
    if y_max - y_min < 1:
        y_min, y_max = -1, 1
    margin = 0.10 * (y_max - y_min)

    graphic = Drawing(900, 530)
    graphic.add(String(450, 505, "Macro-F1 drop from clean input (percentage points)",
                       textAnchor="middle", fontName="Helvetica-Bold", fontSize=14))
    titles = ("Turkish to ASCII", "Deletion", "Insertion", "Repetition")
    for i, (kind, title) in enumerate(zip(KINDS, titles)):
        x, y = 70 + 430 * (i % 2), 72 + 194 * (1 - i // 2)
        plot = LinePlot()
        plot.x, plot.y, plot.width, plot.height = x, y, 345, 140
        plot.data = [[(rate, values[system, kind, rate]) for rate in RATES] for system in systems]
        plot.joinedLines = True
        plot.xValueAxis.valueMin, plot.xValueAxis.valueMax = 4, 21
        plot.xValueAxis.valueSteps = list(RATES)
        plot.xValueAxis.labelTextFormat = "%d"
        plot.yValueAxis.valueMin, plot.yValueAxis.valueMax = y_min - margin, y_max + margin
        plot.yValueAxis.labelTextFormat = "%.1f"
        plot.yValueAxis.visibleGrid = True
        plot.yValueAxis.gridStrokeColor = colors.HexColor("#DDE5EC")
        for j, system in enumerate(systems):
            style = plot.lines[j]
            style.strokeColor = system_colors[system]
            style.strokeWidth = 1.6
            style.symbol = makeMarker("FilledCircle")
            style.symbol.size = 4
            style.symbol.fillColor = system_colors[system]
        graphic.add(plot)
        graphic.add(String(x + 172, y + 152, title, textAnchor="middle",
                           fontName="Helvetica-Bold", fontSize=11))

    graphic.add(String(450, 35, "Target edited share of eligible words (%)",
                       textAnchor="middle", fontSize=10))
    columns = 5 if len(systems) > 8 else 4
    for i, system in enumerate(systems):
        x, y = (36 if columns == 5 else 125) + 175 * (i % columns), 480 - 16 * (i // columns)
        graphic.add(Line(x, y + 3, x + 20, y + 3, strokeColor=system_colors[system], strokeWidth=2))
        graphic.add(String(x + 26, y, system, fontSize=10))
    renderSVG.drawToFile(graphic, str(output / "robustness_curves.svg"))


def report(args):
    benchmark_path = args.data / f"{args.split}.jsonl"
    bench = read_rows(benchmark_path)
    bench_by_id = {row["example_id"]: row for row in bench}
    cells = defaultdict(dict)
    for row in bench:
        cells[row["kind"], row["rate"]][row["row_id"]] = row
    clean = cells["clean", 0]
    row_ids = sorted(clean)
    if (len(bench_by_id) != len(bench) or set(cells) != set(CONDITIONS) or not clean
            or any(cell.keys() != clean.keys() for cell in cells.values())):
        raise ValueError("Benchmark must contain one clean and every noisy variant per row")
    benchmark_hash = sha256(benchmark_path)
    systems, sources = load_predictions(args.predictions, bench_by_id.keys(), benchmark_hash)
    group_keys = sorted({row["group_id"] for row in clean.values()})
    group_ids = {group: i for i, group in enumerate(group_keys)}
    groups = np.array([group_ids[clean[key]["group_id"]] for key in row_ids])
    gold = np.array([LABELS.index(clean[key]["label"]) for key in row_ids])
    generator = np.random.default_rng(args.seed)
    n_groups = len(group_keys)
    weights = generator.multinomial(n_groups, np.full(n_groups, 1 / n_groups),
                                    size=args.bootstrap).astype(np.float32)

    metrics = []
    flips = []
    by_system = {}
    predictions_by_run = {}
    for system, runs in systems.items():
        point_by_cell, draws_by_cell = {}, {}
        for kind, rate in CONDITIONS:
            cell = [cells[kind, rate][key] for key in row_ids]
            count = sum(bool(row["edited_words"]) for row in cell)
            edits = sum(row["edited_words"] for row in cell)
            eligible = sum(row["eligible_words"] for row in cell)
            cubes = np.zeros((n_groups, len(runs), len(LABELS), len(PREDICTION_IDS)), dtype=np.float32)
            invalid, changed_predictions = 0, 0
            for i, (seed, entries) in enumerate(runs.items()):
                preds = np.array([PREDICTION_IDS[entries[row["example_id"]]] for row in cell])
                np.add.at(cubes, (groups, i, gold, preds), 1)
                invalid += int((preds == PREDICTION_IDS[INVALID]).sum())
                run_key = (system, seed)
                if kind == "clean":
                    predictions_by_run[run_key] = preds
                    continue
                old_preds = predictions_by_run[run_key]
                for idx in np.flatnonzero(old_preds != preds):
                    if not cell[idx]["edited_words"]:
                        continue
                    changed_predictions += 1
                    row = cell[idx]
                    flips.append(dict(
                        system=system, seed=seed, example_id=row["example_id"], kind=kind, rate=rate,
                        gold=row["label"], clean_pred=(*LABELS, INVALID)[old_preds[idx]],
                        noisy_pred=(*LABELS, INVALID)[preds[idx]], clean_text=clean[row["row_id"]]["text"],
                        noisy_text=row["text"], edited_words=row["edited_words"],
                    ))
            points = statistics(cubes.sum(axis=0))
            draws = statistics((weights @ cubes.reshape(n_groups, -1)).reshape((-1, *cubes.shape[1:]))).mean(axis=1)
            point_by_cell[kind, rate] = points.mean(axis=0)
            draws_by_cell[kind, rate] = draws
            clean_point = point_by_cell["clean", 0]
            clean_draws = draws_by_cell["clean", 0]
            point = points.mean(axis=0)
            low, high = interval(draws[:, 0])
            drop_low, drop_high = interval(clean_draws[:, 0] - draws[:, 0])
            metrics.append(dict(
                system=system, kind=kind, rate=rate, rows=len(cell), runs=len(runs),
                macro_f1=point[0], accuracy=point[1], **dict(zip(F1_FIELDS, point[2:])),
                macro_f1_sd=points[:, 0].std(ddof=1) if len(runs) > 1 else "",
                macro_f1_ci_low=low, macro_f1_ci_high=high, macro_f1_drop=clean_point[0] - point[0],
                drop_ci_low=drop_low, drop_ci_high=drop_high, changed_rows=count,
                eligible_words=eligible, edited_words=edits, actual_rate=edits / eligible if eligible else "",
                valid_rate=1 - invalid / (len(runs) * len(cell)),
                flip_rate_on_edited=changed_predictions / (len(runs) * count) if count else "",
            ))
        by_system[system] = point_by_cell, draws_by_cell

    comparisons = []
    for first, second in itertools.combinations(systems, 2):
        # Put augmented training first when comparing the two regimes of one encoder.
        if second.endswith("-augmented") and second.removesuffix("-augmented") == first.removesuffix("-clean"):
            first, second = second, first
        for condition in CONDITIONS:
            kind, rate = condition
            a, boot_a = by_system[first]
            b, boot_b = by_system[second]
            low, high = interval(boot_a[condition][:, 0] - boot_b[condition][:, 0])
            acc_low, acc_high = interval(boot_a[condition][:, 1] - boot_b[condition][:, 1])
            comparisons.append(dict(
                system_a=first, system_b=second, kind=kind, rate=rate,
                macro_f1_delta=a[condition][0] - b[condition][0], f1_ci_low=low, f1_ci_high=high,
                accuracy_delta=a[condition][1] - b[condition][1], accuracy_ci_low=acc_low,
                accuracy_ci_high=acc_high,
            ))

    output = args.output
    write_csv(output / "metrics.csv", list(metrics[0]), metrics)
    comparison_fields = ["system_a", "system_b", "kind", "rate", "macro_f1_delta", "f1_ci_low",
                         "f1_ci_high", "accuracy_delta", "accuracy_ci_low", "accuracy_ci_high"]
    write_csv(output / "comparisons.csv", comparison_fields, comparisons)
    write_csv(output / "prediction_flips.csv",
              ["system", "seed", "example_id", "kind", "rate", "gold", "clean_pred", "noisy_pred",
               "clean_text", "noisy_text", "edited_words"], flips)
    if args.audit:
        fields, summary = audit_results(args.audit, bench_by_id)
        write_csv(output / "label_audit_summary.csv", fields, summary)
    if not args.skip_plot:
        make_plot(output, metrics, systems)
    write_json(output / "report.json", dict(
        split=args.split, benchmark_sha256=benchmark_hash, bootstrap_seed=args.seed,
        bootstrap_replicates=args.bootstrap, group_count=n_groups, runs=sources,
    ))
    print(f"{len(systems)} systems on {len(clean)} base texts → {output}")

