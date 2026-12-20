"""One blinded judgment per row. Keep the pairing key outside the annotator file."""
from collections import Counter, defaultdict

from .common import LABELS, read_rows, rng, sha256, write_csv, write_json, write_rows
from .data import table
from .noise import KINDS, RATES


def blind_order(keys, seed):
    generator = rng("blind-order-v2", seed)
    items = [item for pair in keys for item in pair]
    generator.shuffle(items)
    positions = {item: i for i, item in enumerate(items)}
    partners = {item: pair[1 - i] for pair in keys for i, item in enumerate(pair)}
    gap = min(30, max(1, len(keys) // 3))
    for a, b in keys:
        i, j = positions[a], positions[b]
        if abs(i - j) < gap:
            choices = [k for k, candidate in enumerate(items)
                       if abs(i - k) >= gap and abs(positions[partners[candidate]] - j) >= gap]
            k = generator.choice(choices)
            positions[items[k]], positions[b] = j, k
            items[j], items[k] = items[k], items[j]
    return items, min((abs(positions[a] - positions[b]) for a, b in keys), default=0)


def write_blind_review(output, benchmark, per_label, seed):
    clean = {r["row_id"]: r["text"] for r in benchmark if r["kind"] == "clean"}
    strata = defaultdict(list)
    for row in benchmark:
        if row["edited_words"] and row["text"] != clean[row["row_id"]]:
            strata[row["kind"], row["rate"], row["label"]].append(row)
    for key, pool in strata.items():
        rng("blind-pool-v2", seed, *key).shuffle(pool)
    # Give scarce cells the first choice. A source family gets at most one pair.
    keys = sorted(strata, key=lambda key: (len(strata[key]), key))
    seen_groups, seen_texts = set(), set()
    pairs, texts, mapping = [], {}, []
    counts = Counter()
    generator = rng("blind-items-v2", seed)
    for _ in range(per_label):
        for key in keys:
            while strata[key]:
                row = strata[key].pop()
                original = clean[row["row_id"]]
                if row["group_id"] in seen_groups or seen_texts.intersection((original, row["text"])):
                    continue
                seen_groups.add(row["group_id"])
                seen_texts.update((original, row["text"]))
                a, b = (f"T{generator.getrandbits(48):012X}" for _ in range(2))
                if a == b or a in texts or b in texts:
                    raise ValueError("Duplicate blinded item ID")
                pairs.append((a, b))
                texts[a], texts[b] = original, row["text"]
                mapping.append(dict(example_id=row["example_id"], original_id=a, variant_id=b))
                counts[key] += 1
                break
    order, separation = blind_order(pairs, seed)
    write_rows(output / "review_key.jsonl", mapping)
    write_csv(output / "review_blind.csv", ["text", "label", "notes", "item_id"],
              (dict(text=texts[item], label="", notes="", item_id=item) for item in order))
    return dict(split="validation", pairs=len(pairs), items=len(texts), unique_groups=len(seen_groups),
                min_row_distance=separation, target_per_cell=per_label,
                cells={f"{k}/{r}/{l}": counts[k, r, l] for k in KINDS for r in RATES for l in LABELS})


def reconcile(path, mapping, benchmark):
    bench = {r["example_id"]: r for r in benchmark}
    expected = {}
    for pair in mapping:
        variant = bench[pair["example_id"]]
        original = bench[variant["row_id"] + "/clean/0"]
        for item, row in [(pair["original_id"], original), (pair["variant_id"], variant)]:
            if item in expected:
                raise ValueError("Invalid review key")
            expected[item] = row["text"]
    records = table(path, None)
    fields = next(records, [])
    if sorted(fields) != ["item_id", "label", "notes", "text"]:
        raise ValueError("Expected columns: text, label, notes, item_id")
    labels, missing = {}, []
    for i, values in enumerate(records, 2):
        if not any(values):
            continue
        row = dict(zip(fields, values))
        item = row.get("item_id")
        if item not in expected or item in labels or row.get("text") != expected[item]:
            raise ValueError(f"Unexpected ID, repeated ID or modified text at row {i}")
        label = str(row.get("label") or "").strip().lower()
        if not label:
            missing.append(i)
        elif label not in (*LABELS, "uncertain"):
            raise ValueError(f"Unknown label at row {i}")
        labels[item] = label
    if not expected or labels.keys() != expected.keys() or missing:
        raise ValueError(f"Unfinished review: {len(expected)-len(labels)} absent items, "
                         f"{len(missing)} blank labels. First blank rows: {missing[:10]}")
    return [dict(example_id=p["example_id"], label_a=labels[p["original_id"]],
                 label_b=labels[p["variant_id"]]) for p in mapping]


def score_review(args):
    from .common import verify_files
    from .report import audit_results

    verify_files(args.data, "validation.jsonl", "review_key.jsonl")
    bench = read_rows(args.data / "validation.jsonl")
    pairs = reconcile(args.input, read_rows(args.data / "review_key.jsonl"), bench)
    if args.output.exists() and any(args.output.iterdir()):
        raise ValueError("Please use an empty review result folder")
    paired = args.output / "paired_labels.csv"
    write_csv(paired, ["example_id", "label_a", "label_b"], pairs)
    fields, rows = audit_results(paired, {r["example_id"]: r for r in bench})
    write_csv(args.output / "label_audit_summary.csv", fields, rows)
    totals = {name: sum(row[name] for row in rows) for name in fields[2:]}
    definite = totals["preserved"] + totals["changed"]
    write_json(args.output / "audit.json", dict(
        source_sha256=sha256(args.input), manifest_sha256=sha256(args.data / "manifest.json"),
        split="validation", pairs=len(pairs), totals=totals,
        preserved_among_definite=totals["preserved"] / definite if definite else None))
    print(f"{len(pairs)} paired judgments: {totals}")
