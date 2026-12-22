"""Sequential, resumable GPU runner. Runs only the development suite by default."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from robustness.common import ENCODERS, sha256, verify_files, write_json
from robustness import tweet
from robustness.transfer import TRANSFER_ARMS, check_bundle

ARMS = ("clean", *TRANSFER_ARMS)
ORIGINAL_ENCODERS = ("berturk", "electra")


def verify_run(run, encoder, arm, seed, data, bundle):
    m = json.loads((run/"metadata.json").read_text(encoding="utf-8"))
    must = {"encoder":encoder,"seed":seed,"regime":arm,"epochs":3,"batch_size":4,
            "gradient_accumulation":4,"max_length":tweet.MAX_LENGTH if encoder == tweet.NAME else 256,"precision":"fp32",
            "train_sha256":sha256(data/"train.jsonl"),
            "validation_sha256":sha256(data/"validation_clean.jsonl")}
    if arm != "clean":
        must["bundle_sha256"] = sha256(bundle/"manifest.json")
    if encoder == tweet.NAME:
        must.update(revision=tweet.REVISION, source_sha256=tweet.verify_base(),
                    preprocessing=tweet.PREPROCESS)
    if any(m.get(k) != v for k,v in must.items()) or not (run/"best/model.safetensors").exists():
        raise ValueError(f"Different settings or incomplete model: {run}")


def run_queue(args):
    os.environ.update(HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false", OMP_NUM_THREADS="4",
                      MKL_NUM_THREADS="4", PYTHONUTF8="1", HF_HUB_DISABLE_TELEMETRY="1")
    if args.gpu is not None:
        os.environ["CUDA_VISIBLE_DEVICES"] = str(args.gpu)
    logs = args.out/"logs"
    logs.mkdir(parents=True,exist_ok=True)
    status = args.out/"status.json"
    def state(stage, system):
        print(datetime.now().isoformat(timespec="seconds"), stage, system, flush=True)
        write_json(status, dict(stage=stage,system=system,time=datetime.now().isoformat(),
                               encoders=args.encoders, seeds=args.seeds, arms=args.arms))
    def invoke(cmd, name):
        with (logs/f"{name}.log").open("ab") as log:
            rc = subprocess.run([sys.executable,"-u","-m",*map(str,cmd)], stdout=log,
                                stderr=subprocess.STDOUT,check=False).returncode
        if rc:
            state("failed",name)
            raise RuntimeError(f"Exit {rc}: see {logs}/{name}.log")
    verify_files(args.data)
    check_bundle(args.data,args.bundle)
    jobs = [(s,e,a) for s in args.seeds for e in args.encoders for a in args.arms]
    for i,(seed,encoder,arm) in enumerate(jobs):
        name = f"{encoder}-{arm}-{seed}"
        run = args.out/name
        done = run/"metadata.json"
        if args.wait_first and i == 0 and not done.exists():
            state("waiting for current training",name)
            until=time.monotonic()+1800
            while not done.exists():
                if time.monotonic()>until:
                    raise TimeoutError("First model did not finish. Check its log, then resume.")
                time.sleep(5)
        if not done.exists():
            if shutil.disk_usage(args.out).free < 5*1024**3:
                state("insufficient disk space",name)
                raise RuntimeError("Insufficient disk space")
            state("training",name)
            invoke(["robustness","train","--data",args.data,"--output",run,
                    "--base-model",f"data/checkpoints/{encoder}","--encoder",encoder,
                    "--seed",seed,"--regime",arm,"--epochs",3,"--batch-size",4,
                    "--gradient-accumulation",4,"--bundle",args.bundle,"--resume"],name)
        verify_run(run,encoder,arm,seed,args.data,args.bundle)
        if not args.train_only:
            tags = ("A", "D", "guard", "G") if arm == "clean" else (
                {"random":"B", "empirical":"C", "noascii":"E"}[arm],)
            scores = args.out / "scores" / f"{encoder}-{seed}"
            if all(saved_score(scores, t, run, args.bundle) for t in tags):
                continue
            state("validation and external pilot",name)
            invoke(["scripts.score_transfer","--data",args.data,"--bundle",args.bundle,
                    "--out",args.out,"--model-dir",run],name+"-score")
    # A restart can find every prediction committed but a missing summary.
    if not args.train_only:
        for enc in args.encoders:
            if not all((args.out/"summary"/(enc+suffix)).is_file() for suffix in (".csv", ".md")):
                invoke(["scripts.summarize_transfer","--out",args.out,"--encoders",enc],enc+"-summary")
    state("complete",f"{len(jobs)} models")


def saved_score(scores, tag, run, bundle):
    paths = [scores / f"{tag}.{ext}" for ext in ("meta.json", "jsonl", "csv")]
    if not all(p.is_file() for p in paths):
        return False
    meta = json.loads(paths[0].read_text(encoding="utf-8"))
    trained = json.loads((run / "metadata.json").read_text(encoding="utf-8"))
    return (all(meta.get(k) == v for k, v in trained.items())
            and meta.get("arm") == tag and meta.get("split") == "validation"
            and meta.get("bundle") == sha256(bundle / "manifest.json")
            and meta.get("weights") == sha256(run / "best/model.safetensors")
            and meta.get("predictions_sha256") == sha256(paths[1]))


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path)
    ap.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle",type=Path,default=Path("data/transfer_v2"))
    ap.add_argument("--gpu",type=int)
    ap.add_argument("--seeds",nargs="+",type=int,choices=[42,43,44],default=[42,43,44])
    ap.add_argument("--encoders",nargs="+",choices=ENCODERS,default=list(ORIGINAL_ENCODERS))
    ap.add_argument("--arms",nargs="+",choices=ARMS,default=list(ARMS))
    ap.add_argument("--wait-first",action="store_true")
    ap.add_argument("--train-only",action="store_true")
    args = ap.parse_args()
    if args.out is None:
        args.out = Path("results/tweet_v1" if tweet.NAME in args.encoders else "results/six_v1")
    run_queue(args)
