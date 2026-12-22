"""Run from the project root with python -m scripts.validation_noise_audit.

Offline validation-only audit. No training, predictions or raw text export.
"""
import os
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from transformers import AutoTokenizer, __version__

from robustness.common import read_rows, sha256, verify_files, write_json
from robustness.noise import ASCII, CONDITIONS, KINDS, TOKEN, eligible

DATA = Path("data/fsmtsad_v2")
OUT = Path("results/validation_noise_audit/summary.json")
LIMIT = 256


def has_common_position(text):
    """A single internal letter can be ASCII-folded, deleted, repeated or preceded by an insertion."""
    return any(all(eligible(word, kind) for kind in KINDS)
               and word[1:-2] != word[1:-2].translate(ASCII)
               for word in (match[0] for match in TOKEN.finditer(text)))


def encode(name, texts):
    directory = Path("data/checkpoints") / name
    tok = AutoTokenizer.from_pretrained(directory, local_files_only=True, use_fast=True)
    ids = {}
    for i in range(0, len(texts), 512):
        batch = texts[i:i + 512]
        values = tok(batch, add_special_tokens=True, padding=False, truncation=False,
                     verbose=False)["input_ids"]
        ids.update(zip(batch, values, strict=True))
    meta = {"class": type(tok).__name__, "vocab_sha256": sha256(directory / "vocab.txt"),
            "config_sha256": sha256(directory / "tokenizer_config.json")}
    return ids, meta


def main():
    name = "validation.jsonl"
    manifest = verify_files(DATA, name)
    rows = read_rows(DATA / name)
    clean = {r["row_id"]: r for r in rows if r["kind"] == "clean"}
    if not clean or any(r["split"] != "validation" for r in rows):
        raise ValueError("Expected validation data only")
    cells = defaultdict(list)
    for r in rows:
        cells[r["kind"], r["rate"]].append(r)
    if set(cells) != set(CONDITIONS) or any(
        Counter(r["row_id"] for r in cell) != Counter(clean.keys()) for cell in cells.values()
    ):
        raise ValueError("Expected one row per source and condition")
    texts = sorted(set(r["text"] for r in rows))
    first, b = encode("berturk", texts)
    second, e = encode("electra", texts)
    mismatches = sum(first[t] != second[t] for t in texts)
    common = [r for r in clean.values() if has_common_position(r["text"])]
    result = dict(protocol=manifest["protocol"], noise_seed=manifest["noise_seed"],
                  common_position_rows=len(common), common_position_groups=len({r["group_id"] for r in common}),
                  validation_sha256=sha256(DATA / name), transformers=__version__,
                  berturk=b, electra=e, differing_unique_sequences=mismatches,
                  source_rows=len(clean), groups=len({r["group_id"] for r in clean.values()}),
                  rows=len(rows), distinct_inputs=len(texts), token_limit=LIMIT,
                  clean_over_limit=sum(len(first[r["text"]]) > LIMIT for r in clean.values()),
                  measurements="BERTurk, including special tokens, before truncation", cells=[])
    for kind, rate in CONDITIONS[1:]:
        counts = Counter(eligible_words=0, edited_words=0, changed_rows=0, edited_chars=0,
                         ids_differ=0, longer=0, delta_tokens=0, newly_over_limit=0)
        cell = cells[kind, rate]
        for r in cell:
            x, y = clean[r["row_id"]]["text"], r["text"]
            counts["eligible_words"] += r["eligible_words"]
            counts["edited_words"] += r["edited_words"]
            if bool(r["edited_words"]) != (x != y):
                raise ValueError("Edit-count mismatch")
            if x == y:
                continue
            # These conditions use only substitutions or only inserts/deletes.
            chars = (sum(a != b for a, b in zip(x, y, strict=True))
                     if kind == "ascii" else abs(len(x) - len(y)))
            before, after = first[x], first[y]
            counts.update(changed_rows=1, edited_chars=chars, ids_differ=before != after,
                          longer=len(after) > len(before), delta_tokens=len(after) - len(before),
                          newly_over_limit=len(before) <= LIMIT < len(after))
        result["cells"].append(dict(kind=kind, rate=rate, rows=len(cell), **counts))
    write_json(OUT, result)
    print(OUT, result["distinct_inputs"], "unique strings,", mismatches, "tokenizer mismatches")


if __name__ == "__main__":
    main()
