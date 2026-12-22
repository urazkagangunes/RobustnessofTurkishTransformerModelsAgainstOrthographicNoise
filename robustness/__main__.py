import argparse
import shutil
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from zipfile import ZipFile

from .common import ENCODERS, LLMS, verify_files
from .data import prepare
from .llm import classify


SOURCE_ARCHIVE = "https://codeload.github.com/kevserbusrazumberoglu/FSMTSAD/zip/1279faaf05fb288734f0f666bce42a48f92c2932"


def fetch(args):
    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output / "FSMTSAD.zip"
    if not archive.exists():
        with urlopen(SOURCE_ARCHIVE, timeout=30) as response, archive.with_suffix(".part").open("wb") as stream:
            shutil.copyfileobj(response, stream)
        with ZipFile(archive.with_suffix(".part")):
            pass
        archive.with_suffix(".part").replace(archive)
    with ZipFile(archive) as bundle:
        files = [
            member for member in bundle.infolist()
            if "FSMTSA_Dataset" in member.filename.split("/")
            and Path(member.filename).suffix.lower() in (".csv", ".tsv", ".xlsx")
        ]
        if not files:
            raise ValueError(f"No CSV, TSV or XLSX tables in {archive}")
        for member in files:
            path = args.output / Path(member.filename).name
            if not path.exists():
                with bundle.open(member) as source, path.open("xb") as stream:
                    shutil.copyfileobj(source, stream)
            print(path)


def positive_int(value):
    integer = int(value)
    if integer < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer")
    return integer


def threshold(value):
    number = float(value)
    if not 0 < number <= 1:
        raise argparse.ArgumentTypeError("Expected a threshold in (0, 1]")
    return number


def run_train(args):
    from .encoders import train

    train(args)


def run_predict(args):
    from .encoders import predict

    predict(args)


def run_report(args):
    from .report import report

    report(args)


def parser():
    cli = argparse.ArgumentParser(description="Turkish sentiment robustness benchmark")
    commands = cli.add_subparsers(dest="command", required=True)

    download = commands.add_parser("fetch", help="download the authors' FSMTSAD archive")
    download.add_argument("--output", type=Path, default=Path("data/upstream"))
    download.set_defaults(run=fetch)

    prep = commands.add_parser("prepare", help="make grouped splits and paired spelling variants")
    prep.add_argument("--input", type=Path, required=True)
    prep.add_argument("--output", type=Path, required=True)
    prep.add_argument("--label-scheme", choices=("signed", "zero-based"), default="zero-based")
    for name in ("sheet", "text-column", "label-column", "source-column", "family-column"):
        prep.add_argument(f"--{name}")
    prep.add_argument("--seed", type=int, default=42)
    prep.add_argument("--noise-seed", type=int, default=1729)
    prep.add_argument("--near-threshold", type=threshold, default=0.50)
    prep.add_argument("--pilot-ids", type=Path, help="prior review and validation IDs excluded from final testing")
    prep.add_argument("--validation-per-class", type=positive_int)
    prep.add_argument("--test-per-class", type=positive_int)
    prep.add_argument("--audit-per-label", type=positive_int, default=5)
    prep.set_defaults(run=prepare)

    from .review import score_review
    from .leakage import verify

    checking = commands.add_parser("verify", help="recheck split integrity and cross-split similarities")
    checking.add_argument("--data", type=Path, required=True)
    checking.set_defaults(run=verify)

    review = commands.add_parser("audit", help="score a completed single-text validation review")
    review.add_argument("--data", type=Path, required=True)
    review.add_argument("--input", type=Path, required=True)
    review.add_argument("--output", type=Path, required=True)
    review.set_defaults(run=score_review)

    training = commands.add_parser("train", help="fine-tune a Turkish encoder on the training split")
    training.add_argument("--data", type=Path, required=True)
    training.add_argument("--output", type=Path, required=True)
    training.add_argument("--encoder", choices=ENCODERS, required=True)
    training.add_argument("--regime", choices=("clean", "augmented", "random", "empirical", "noascii"), required=True)
    training.add_argument("--bundle", type=Path, help="Prepared transfer dataset directory")
    training.add_argument("--seed", type=int, default=42)
    training.add_argument("--revision", default="main")
    training.add_argument("--base-model", help="override with a local checkpoint or Hugging Face repository")
    training.add_argument("--epochs", type=positive_int, default=3)
    training.add_argument("--batch-size", type=positive_int, default=8)
    training.add_argument("--gradient-accumulation", type=positive_int, default=2)
    training.add_argument("--max-length", type=positive_int, default=256)
    training.add_argument("--cpu", action="store_true")
    training.add_argument("--fp16", action="store_true", help="use CUDA mixed precision")
    training.add_argument("--resume", action="store_true")
    training.set_defaults(run=run_train)

    prediction = commands.add_parser("predict", help="predict the shared validation or test input with a fine-tuned model")
    prediction.add_argument("--data", type=Path, required=True)
    prediction.add_argument("--model-dir", type=Path, required=True)
    prediction.add_argument("--output", type=Path, required=True)
    prediction.add_argument("--split", choices=("validation", "test"), default="validation")
    prediction.add_argument("--batch-size", type=positive_int, default=16)
    prediction.add_argument("--cpu", action="store_true")
    prediction.set_defaults(run=run_predict)

    llm = commands.add_parser("llm", help="resumable zero-shot predictions with Ollama, OpenAI, Bilge or OpenCode Jev Free")
    llm.add_argument("--data", type=Path, required=True)
    llm.add_argument("--system", choices=LLMS, required=True)
    llm.add_argument("--model", help="model tag, API ID or Bilge folder (Jev only accepts jev-1.13-free)")
    llm.add_argument("--revision", default="main", help="Hugging Face revision for Bilge")
    llm.add_argument("--bilge-ollama", action="store_true", help="use a locally imported Bilge GGUF")
    llm.add_argument("--ollama-context", type=positive_int, default=4096, help="Ollama context window in tokens")
    llm.add_argument("--output", type=Path, required=True)
    llm.add_argument("--split", choices=("validation", "test"), default="validation")
    llm.add_argument("--seed", type=int, default=42)
    llm.add_argument("--limit", type=positive_int, help="maximum new requests in this invocation")
    llm.set_defaults(run=classify)

    reporting = commands.add_parser("report", help="score predictions on a common paired benchmark")
    reporting.add_argument("--data", type=Path, required=True)
    reporting.add_argument("--output", type=Path, required=True)
    reporting.add_argument("--predictions", nargs="+", required=True, help="JSONL paths or glob expressions")
    reporting.add_argument("--split", choices=("validation", "test"), default="validation")
    reporting.add_argument("--bootstrap", type=positive_int, default=2000)
    reporting.add_argument("--seed", type=int, default=2026)
    reporting.add_argument("--audit", type=Path)
    reporting.add_argument("--skip-plot", action="store_true")
    reporting.set_defaults(run=run_report)
    return cli


if __name__ == "__main__":
    cli = parser()
    args = cli.parse_args()
    if args.command in ("llm", "predict") and args.output.suffix.lower() != ".jsonl":
        cli.error("--output must end with .jsonl")
    if args.command == "llm" and args.bilge_ollama and args.system != "bilge":
        cli.error("--bilge-ollama requires --system bilge")
    try:
        if args.command in ("report", "llm"):
            verify_files(args.data)
        args.run(args)
    except (ValueError, OSError, RuntimeError, ImportError, URLError) as error:
        cli.exit(1, f"Error: {error}\n")

