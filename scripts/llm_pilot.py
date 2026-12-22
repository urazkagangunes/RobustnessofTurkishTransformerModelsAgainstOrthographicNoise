"""Build the small, balanced validation pilot without reading train or test texts."""
import argparse
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

from robustness.common import LABELS, read_rows, sha256, verify_files, write_json, write_rows
from robustness.llm import classify
from robustness.noise import CONDITIONS, KINDS


SOURCE = Path("data/fsmtsad_v2")
OUTPUT = Path("results/llm_pilot_v2")
PER_CLASS = 2
PILOT_SHA256 = "d5a9a93bdd275d7c1d4ae090363867fd47babc87783f16ab5deedc7f95f23f6b"


def select(rows):
    families = defaultdict(list)
    for row in rows:
        if row["split"] != "validation":
            raise ValueError("Only validation rows may enter the pilot")
        families[row["row_id"]].append(row)
    selected = []
    groups = set()
    counts = Counter()
    for rid, variants in sorted(families.items()):
        cells = {(v["kind"], v["rate"]): v for v in variants}
        if len(variants) != len(CONDITIONS) or cells.keys() != set(CONDITIONS):
            raise ValueError(f"Incomplete conditions for {rid}")
        clean = cells["clean", 0]
        label, group, text = clean["label"], clean["group_id"], clean["text"]
        if any(v["label"] != label or v["group_id"] != group for v in variants):
            raise ValueError(f"Inconsistent family for {rid}")
        if group in groups or counts[label] >= PER_CLASS or label not in LABELS:
            continue
        if not 40 <= len(text) <= 110 or re.search(r"[@#\d/]|https?|www\.", text, re.I):
            continue
        if any(cells[k, 20]["text"] == text for k in KINDS):
            continue
        groups.add(group)
        counts[label] += 1
        selected.extend(cells[c] for c in CONDITIONS)
    if any(counts[label] != PER_CLASS for label in LABELS):
        raise ValueError("Not enough independent validation groups")
    return selected


def prepare():
    source = verify_files(SOURCE, "validation.jsonl")
    if source["protocol"] != "grouped-v2":
        raise ValueError("Expected the grouped-v2 benchmark")
    rows = select(read_rows(SOURCE / "validation.jsonl"))
    path = OUTPUT / "validation.jsonl"
    if path.exists() and read_rows(path) != rows:
        raise ValueError("Existing pilot sample is different. Preserve its results separately.")
    write_rows(path, rows)
    manifest = dict(protocol="llm-pilot-v2", split="validation",
                    source_sha256=source["file_sha256"]["validation.jsonl"],
                    file_sha256={path.name: sha256(path)}, per_class=PER_CLASS,
                    rows=len(rows), groups=len({r["group_id"] for r in rows}),
                    edited=sum(r["edited_words"] > 0 for r in rows),
                    distinct=len({r["text"] for r in rows}))
    write_json(OUTPUT / "manifest.json", manifest)
    print(manifest)


def check():
    verify_files(OUTPUT, "validation.jsonl")
    if sha256(OUTPUT / "validation.jsonl") != PILOT_SHA256:
        raise ValueError("Unexpected pilot file. Do not send a different sample.")
    print("Verified the fixed validation pilot.")


def local(system, workers):
    check()
    bilge = system == "bilge"
    args = SimpleNamespace(system=system, split="validation", seed=42, data=OUTPUT, limit=40,
                           model="orthography-bilge-9b-compat:q4_k_m" if bilge else None,
                           bilge_ollama=bilge, ollama_context=1024, ollama_timeout=1200,
                           output=OUTPUT / "predictions" / f"{system}.jsonl")
    classify(args, ollama_workers=workers)


def scores(rows, predictions):
    clean = {r["row_id"]: predictions[r["example_id"]] for r in rows if r["kind"] == "clean"}
    edited = [r for r in rows if r["edited_words"]]
    unique = {}
    for r in edited:
        key = (r["row_id"], r["text"])
        if key in unique and predictions[unique[key]["example_id"]] != predictions[r["example_id"]]:
            raise ValueError("Inconsistent prediction for the same input")
        unique[key] = r

    def correct(sample):
        return sum(predictions[r["example_id"]] == r["label"] for r in sample)

    def flips(sample):
        return sum(predictions[r["example_id"]] != clean[r["row_id"]] for r in sample)

    changes = defaultdict(Counter)
    for r in unique.values():
        old = clean[r["row_id"]]
        new = predictions[r["example_id"]]
        if old != new:
            outcome = "corrected" if new == r["label"] else "lost" if old == r["label"] else "still_wrong"
            changes[r["kind"]][outcome] += 1
    return dict(clean_correct=correct(r for r in rows if r["kind"] == "clean"),
                clean_predictions=dict(Counter(clean.values())),
                valid=sum(v in LABELS for v in predictions.values()),
                edited_correct=correct(edited), edited_flips=flips(edited),
                unique_changes_by_kind=dict(changes),
                unique_edited_correct=correct(unique.values()), unique_edited_flips=flips(unique.values()))


def summarize():
    from robustness.report import load_predictions, report

    check()
    rows = read_rows(OUTPUT / "validation.jsonl")
    files = [str(OUTPUT / "predictions" / "*.jsonl")]
    runs, sources = load_predictions(files, {r["example_id"] for r in rows}, PILOT_SHA256)
    report(SimpleNamespace(data=OUTPUT, predictions=files, split="validation", seed=2026, bootstrap=2000,
                           output=OUTPUT / "report", skip_plot=True, audit=None))
    with (OUTPUT / "report" / "metrics.csv").open(encoding="utf-8", newline="") as stream:
        metrics = list(csv.DictReader(stream))
    summary = dict(split="validation", benchmark_sha256=PILOT_SHA256, seed=42,
                   clean=sum(r["kind"] == "clean" for r in rows), total=len(rows),
                   edited=sum(bool(r["edited_words"]) for r in rows),
                   unique_edited=len({r["text"] for r in rows if r["edited_words"]}), systems={})
    for meta in sources:
        name = meta["system"]
        if meta["seed"] != 42 or meta["split"] != "validation" or meta["requests"] != 40:
            raise ValueError(f"Unexpected pilot settings for {name}")
        info = {k: meta[k] for k in ("model", "response_model", "requests", "digest", "quantization",
                                      "ollama_version", "num_ctx", "authentication", "transport") if k in meta}
        if name == "gpt-oss":
            info.update(thinking=meta["thinking"], max_output_tokens=meta["max_output_tokens"])
        if name == "jev":
            db_path = Path(meta["prediction_path"]).with_suffix(".sqlite3")
            with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as db:
                usages = [json.loads(raw)["usage"] for raw, in db.execute("SELECT raw FROM predictions")]
            if len(usages) != 40 or any(u["cost"] != 0 or u["opencode"]["billing_source"] != "free"
                                        for u in usages):
                raise ValueError("Could not verify free Jev usage")
            info.update(free_responses=len(usages), total_cost=0)
        info.update(scores(rows, runs[name][42]))
        cells = {f"{r['kind']}/{r['rate']}": float(r["macro_f1"])
                 for r in metrics if r["system"] == name}
        info["clean_macro_f1"] = round(cells.pop("clean/0"), 6)
        info["mean_noisy_macro_f1"] = round(sum(cells.values()) / len(cells), 6)
        info["noisy_macro_f1"] = {key: round(value, 6) for key, value in cells.items()}
        summary["systems"][name] = info
    write_json(OUTPUT / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Only verify the reviewed 40-input sample")
    actions.add_argument("--local", choices=("bilge", "llama", "deepseek", "gpt-oss"))
    actions.add_argument("--summarize", action="store_true", help="Score all completed runs locally")
    cli.add_argument("--workers", type=int, choices=range(1, 41), default=1)
    options = cli.parse_args()
    if options.check:
        check()
    elif options.local:
        local(options.local, options.workers)
    elif options.summarize:
        summarize()
    else:
        prepare()
