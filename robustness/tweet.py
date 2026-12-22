"""Pinned, unadapted TurkishBERTweet. Public weights only, no Hub code."""
import json
from pathlib import Path

from .common import ENCODERS, sha256
from .transfer import lower

NAME = "turkishbertweet"
REPO = ENCODERS[NAME]
REVISION = "b7a3f263649e6f7889d665555762a9aa827c860b"
BASE = Path("data/checkpoints") / NAME
FILES = ("config.json", "tokenizer_config.json", "special_tokens_map.json",
         "merges.txt", "vocab.json", "tokenizer.json", "pytorch_model.bin")
MAX_LENGTH = 128
PREPROCESS = "tr-lower-v1"
WEIGHTS = "5fdbc361f60c5f82c9f3b63e163c94cb36f8e08caa60370c958d7741339226fd"


def model_inputs(texts, encoder):
    # No spelling correction, URL, emoji or hashtag replacement in the matched study.
    return [lower(s) for s in texts] if encoder == NAME else texts


def verify_base(directory=BASE):
    directory = Path(directory)
    path = directory / "source.json"
    if not path.exists():
        raise FileNotFoundError("Run TurkishBERTweet_Indir.cmd first")
    source = json.loads(path.read_text(encoding="utf-8"))
    if source["repo"] != REPO or source["revision"] != REVISION or set(source["files"]) != set(FILES):
        raise ValueError("Unexpected TurkishBERTweet repository, revision or file set")
    if source["files"]["pytorch_model.bin"] != WEIGHTS:
        raise ValueError("Wrong TurkishBERTweet base weights")
    for name in FILES:
        if sha256(directory / name) != source["files"][name]:
            raise ValueError("Changed model file: " + name)
    config = json.loads((directory / "config.json").read_text(encoding="utf-8"))
    if (config["model_type"] != "roberta" or config["architectures"] != ["RobertaForMaskedLM"]
            or config["vocab_size"] != 100000 or config["max_position_embeddings"] < 130):
        raise ValueError("Expected original TurkishBERTweet masked language model")
    return sha256(path)
