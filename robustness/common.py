import csv
import hashlib
import json
import random
from pathlib import Path
from tempfile import NamedTemporaryFile


LABELS = ("negative", "neutral", "positive")
ENCODERS = {
    "berturk": "dbmdz/bert-base-turkish-cased",
    "electra": "dbmdz/electra-base-turkish-cased-discriminator",
    "turkishbertweet": "VRLLab/TurkishBERTweet",
}
BILGE_MODEL = "BILGEM-AI/Bilge-9B-base"
JEV_FREE_MODEL = "jev-1.13-free"
LLMS = {
    "llama": ("ollama", "llama3.1:8b"),
    "deepseek": ("ollama", "deepseek-r1:8b-0528-qwen3-q4_K_M"),
    "gpt-oss": ("ollama", "gpt-oss:20b"),
    "openai": ("openai", "gpt-6-luna"),
    "bilge": ("transformers", BILGE_MODEL),
    "jev": ("opencode", JEV_FREE_MODEL),
}
INVALID = "invalid"


def rng(*parts):
    return random.Random(json.dumps(parts, ensure_ascii=False))


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_files(data, *files):
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf-8"))
    for name in files or manifest["file_sha256"]:
        if manifest["file_sha256"].get(name) != sha256(data / name):
            raise ValueError(f"Missing or modified benchmark file: {name}")
    return manifest


def read_rows(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def write_atomic(path, writer):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent,
                                delete=False) as stream:
            temp = Path(stream.name)
            writer(stream)
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def write_rows(path, rows):
    def write(stream):
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")

    write_atomic(path, write)


def write_json(path, value):
    write_atomic(path, lambda stream: json.dump(value, stream, ensure_ascii=False, indent=2))


def write_csv(path, fields, rows):
    def write(stream):
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)

    write_atomic(path, write)

