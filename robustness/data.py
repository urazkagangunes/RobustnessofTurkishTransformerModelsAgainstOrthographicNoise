import csv
import hashlib
import io
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from .common import LABELS, rng, sha256, write_csv, write_json, write_rows
from .noise import ASCII, variants


SPLITS = ("train", "validation", "test")
FRACTIONS = (0.8, 0.1, 0.1)
TEXT_FIELDS = ("text", "review", "sentence", "yorum", "metin", "content", "tweet", "yorumlar")
LABEL_FIELDS = ("polarity", "sentiment", "label", "score", "duygu", "etiket", "class")
SOURCE_FIELDS = ("source", "type", "kaynak", "origin")
LABEL_ALIASES = {
    "negative": "negative", "negatif": "negative", "olumsuz": "negative",
    "neutral": "neutral", "notr": "neutral", "tarafsiz": "neutral",
    "positive": "positive", "pozitif": "positive", "olumlu": "positive",
}


def field_key(value):
    return str(value).strip().translate(ASCII).casefold().replace(" ", "_")


def table(path, sheet):
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook

        book = load_workbook(path, read_only=True, data_only=True)
        try:
            if sheet is None and len(book.sheetnames) > 1:
                raise ValueError(f"Specify --sheet from {book.sheetnames}")
            rows = iter(book[sheet or book.sheetnames[0]].values)
            yield [str(value or "") for value in next(rows, ())]
            yield from rows
        finally:
            book.close()
        return
    if path.suffix.lower() not in (".csv", ".tsv"):
        raise ValueError("Use a CSV, TSV, or XLSX data file")
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1254")
    try:
        delimiter = csv.Sniffer().sniff(text[:8192], delimiters=",;\t").delimiter
    except csv.Error:
        delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    yield from csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)


def resolve(fields, requested, aliases, required=False):
    indices = {field_key(field): index for index, field in enumerate(fields)}
    for name in (field_key(requested),) if requested else aliases:
        if name in indices:
            return indices[name]
    if required or requested:
        raise ValueError(f"Column {requested or aliases} missing. Available columns: {fields}")
    return None


def value_at(row, index):
    if index is None or index >= len(row) or row[index] is None:
        return ""
    return str(row[index]).strip()


def load_dataset(path, label_scheme, sheet=None, text_column=None, label_column=None,
                 source_column=None, family_column=None):
    records = table(path, sheet)
    fields = next(records, [])
    text_index = resolve(fields, text_column, TEXT_FIELDS, required=True)
    label_index = resolve(fields, label_column, LABEL_FIELDS, required=True)
    source_index = resolve(fields, source_column, SOURCE_FIELDS)
    family_index = resolve(fields, family_column, ())
    numbers = dict(zip(("-1", "0", "1") if label_scheme == "signed" else ("0", "1", "2"), LABELS))
    raw_labels = Counter()
    by_text = defaultdict(list)
    empty = 0
    for line, row in enumerate(records, 2):
        text = unicodedata.normalize("NFC", value_at(row, text_index))
        raw_label = field_key(value_at(row, label_index)).replace("−", "-")
        if not text:
            empty += 1
            continue
        label = LABEL_ALIASES.get(raw_label) or numbers.get(raw_label.removesuffix(".0"))
        if label is None:
            raise ValueError(f"Unknown label {raw_label!r} in record {line}; check --label-scheme")
        raw_labels[label] += 1
        by_text[" ".join(text.split())].append(
            (text, label, value_at(row, source_index), value_at(row, family_index))
        )

    rows, exact_duplicates, conflicting = [], 0, 0
    for key, copies in by_text.items():
        labels = {copy[1] for copy in copies}
        if len(labels) > 1:
            conflicting += len(copies)
            continue
        exact_duplicates += len(copies) - 1
        text, label, _, _ = copies[0]
        rows.append({
            "row_id": hashlib.sha256(key.encode("utf-8")).hexdigest(),
            "text": text,
            "label": label,
            "sources": sorted({copy[2] for copy in copies if copy[2]}),
            "families": sorted({copy[3] for copy in copies if copy[3]}),
        })
    stats = {
        "input_rows": sum(raw_labels.values()) + empty, "input_labels": dict(raw_labels),
        "empty_text": empty, "exact_duplicates_removed": exact_duplicates,
        "conflicting_exact_rows_removed": conflicting, "retained_rows": len(rows),
        "with_sources": sum(bool(row["sources"]) for row in rows),
        "with_families": sum(bool(row["families"]) for row in rows),
        "source_column": fields[source_index] if source_index is not None else None,
        "family_column": fields[family_index] if family_index is not None else None,
    }
    return rows, stats


def normalized(text):
    normalized_words = re.findall(r"\w+", text.translate(ASCII).casefold(), flags=re.UNICODE)
    return " ".join(normalized_words) or text.casefold()


WORD_THRESHOLD = 0.70


def features(key, width):
    if width == 0:
        tokens = set(key.split())
        return tokens if len(tokens) >= 3 else set()
    return {key[j:j + width] for j in range(len(key) - width + 1)}


def similar_pairs(keys, width, threshold):
    import numpy as np

    shingles = {}
    index = defaultdict(list)
    for i, key in keys.items():
        pieces = features(key, width)
        if pieces:
            shingles[i] = pieces
            for piece in pieces:
                index[piece].append(i)
    if not shingles:
        return
    sizes = np.zeros(max(shingles) + 1, dtype=np.int32)
    postings = {token: np.asarray(ids, dtype=np.int32) for token, ids in index.items()}
    # Process shorter sets first. Even if every skipped frequent token matches,
    # the overlap must reach t*(size_i + size_j)/(1+t) to attain Jaccard t.
    for i, pieces in sorted(shingles.items(), key=lambda item: len(item[1])):
        size = len(pieces)
        minimum_size = math.ceil(threshold * size - 1e-12)
        skipped = minimum_size // 2
        prefix = sorted((postings[p] for p in pieces), key=len)[:size - skipped]
        upper = np.bincount(np.concatenate(prefix), minlength=len(sizes)) + skipped
        possible = (sizes >= minimum_size) & (upper * (1 + threshold) + 1e-10 >= threshold * (sizes + size))
        for j in np.flatnonzero(possible).tolist():
            overlap = len(pieces & shingles[j])
            if overlap / (size + len(shingles[j]) - overlap) >= threshold:
                yield i, j
        sizes[i] = size


def group_rows(rows, threshold):
    parents = list(range(len(rows)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def union(i, j):
        left, right = sorted((root(i), root(j)))
        parents[right] = left

    exact, family = {}, {}
    for i, row in enumerate(rows):
        key = normalized(row["text"])
        for value in row["families"]:
            union(i, family.setdefault(value, i))
        if key in exact:
            union(i, exact[key])
        else:
            exact[key] = i
    keys = {i: key for key, i in exact.items()}
    for width, cutoff in ((4, threshold), (3, threshold), (0, WORD_THRESHOLD)):
        for i, j in similar_pairs(keys, width, cutoff):
            union(i, j)

    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[root(i)].append(row)
    for group in groups.values():
        group_id = min(row["row_id"] for row in group)
        for row in group:
            row["group_id"] = group_id
    return list(groups.values())


def assign_splits(groups, seed, reviewed=(), developed=()):
    totals = Counter(row["label"] for group in groups for row in group)
    if any(totals[label] < 3 for label in LABELS):
        raise ValueError("At least three retained records per class are required")
    targets = [{label: max(1, fraction * totals[label]) for label in LABELS} for fraction in FRACTIONS]
    for label in LABELS:
        targets[0][label] = totals[label] - sum(target[label] for target in targets[1:])
    counts = [Counter() for _ in SPLITS]
    partitions = {split: [] for split in SPLITS}
    generator = rng("split", seed)
    generator.shuffle(groups)
    groups.sort(key=len, reverse=True)
    for group in groups:
        labels = Counter(row["label"] for row in group)

        def cost(i):
            return sum(
                n * (2 * (counts[i][label] - targets[i][label]) + n) / targets[i][label]
                for label, n in labels.items()
            )

        # Keep the entire connected component of every previously seen example
        # out of final testing, and previously annotated groups out of validation.
        allowed = 3
        if any(row["row_id"] in reviewed for row in group):
            allowed = 1
        elif any(row["row_id"] in developed for row in group):
            allowed = 2
        selected = min(range(allowed), key=cost)
        partitions[SPLITS[selected]].extend(group)
        counts[selected].update(labels)
    for split, distribution in zip(SPLITS, counts):
        if any(distribution[label] == 0 for label in LABELS):
            raise ValueError(f"Grouped split {split} misses a class: {dict(distribution)}")
        partitions[split].sort(key=lambda row: row["row_id"])
    return partitions, dict(zip(SPLITS, (dict(count) for count in counts)))


def sample_partition(rows, cap, seed, split):
    if cap is None:
        return rows
    by_label = defaultdict(list)
    for row in rows:
        by_label[row["label"]].append(row)
    sample = []
    for label, examples in sorted(by_label.items()):
        generator = rng(split, "subsample", seed, label)
        sample.extend(generator.sample(examples, min(cap, len(examples))))
    return sorted(sample, key=lambda row: row["row_id"])


def prepare(args):
    if args.output.exists() and any(args.output.iterdir()):
        raise ValueError(f"Choose an empty preparation directory: {args.output}")
    rows, stats = load_dataset(args.input, args.label_scheme, args.sheet, args.text_column,
                               args.label_column, args.source_column, args.family_column)
    exposure = dict(input_sha256=sha256(args.input), reviewed=[], developed=[])
    standard = Path(__file__).resolve().parent.parent / "protocol" / "pilot_ids.json"
    if args.pilot_ids is None and standard.exists():
        known = json.loads(standard.read_text(encoding="utf-8"))
        if known["input_sha256"] == exposure["input_sha256"]:
            exposure = known
    if args.pilot_ids:
        exposure = json.loads(args.pilot_ids.read_text(encoding="utf-8"))
        if exposure["input_sha256"] != sha256(args.input):
            raise ValueError("The pilot ID list belongs to another dataset")
    groups = group_rows(rows, args.near_threshold)
    export_splits(args, stats, groups, exposure)


def export_splits(args, stats, groups, exposure):
    from .leakage import check_splits
    from .review import write_blind_review

    partitions, class_counts = assign_splits(groups, args.seed, set(exposure["reviewed"]),
                                             set(exposure["developed"]))
    output = args.output
    validation_rows = sample_partition(partitions["validation"], args.validation_per_class, args.seed, "validation")
    validation = list(variants(validation_rows, "validation", args.noise_seed))
    test_rows = sample_partition(partitions["test"], args.test_per_class, args.seed, "test")
    test = list(variants(test_rows, "test", args.noise_seed))
    leakage, reserved = check_splits(partitions, {"validation": validation, "test": test},
                                     exposure, args.near_threshold)
    write_json(output / "pilot_ids.json", exposure)
    write_rows(output / "reserved.jsonl", sorted(reserved))
    write_rows(output / "train.jsonl", partitions["train"])
    for split in ("validation", "test"):
        write_rows(output / f"{split}_clean.jsonl", partitions[split])
    write_rows(output / "validation.jsonl", validation)
    write_rows(output / "test.jsonl", test)
    review = write_blind_review(output, validation, args.audit_per_label, args.noise_seed)
    manifest = dict(
        stats, input_path=str(args.input), input_sha256=sha256(args.input),
        label_scheme=args.label_scheme, split_seed=args.seed, noise_seed=args.noise_seed,
        protocol="grouped-v2", near_threshold=args.near_threshold, word_threshold=WORD_THRESHOLD,
        groups=len(groups), largest_group=max(map(len, groups)), leakage_check=leakage, review=review,
        non_singleton_groups=sum(len(group) > 1 for group in groups), split_labels=class_counts,
        test_labels=dict(Counter(row["label"] for row in test_rows)), test_per_class=args.test_per_class,
        validation_per_class=args.validation_per_class,
        validation_variants=len(validation), test_variants=len(test),
        file_sha256={path.name: sha256(path) for path in sorted(output.iterdir()) if path.is_file()},
    )
    write_json(output / "manifest.json", manifest)
    print(f"{stats['retained_rows']} rows, {len(groups)} groups, {len(test)} paired test inputs → {output}")

