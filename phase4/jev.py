"""Resume only the approved, anonymous Jev run on the frozen shared test sample."""
import argparse
from contextlib import closing
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import sqlite3
from types import SimpleNamespace

from robustness.common import sha256, write_json
from robustness.llm import RequestFailure
from scripts.phase2_benchmark import run

PROJECT = Path(__file__).resolve().parents[1]
STAGE = PROJECT/"results/phase3"
WORK = STAGE/"run"
BASE = STAGE/"evaluation"
FOLDER = BASE/"test/shared"
PRED = FOLDER/"predictions"
ART = PROJECT/"results/phase4"
STATE = ART/"jev_status.json"
TARGET = "d9df3ac3450edee410182801aa9a27550927552f4b06cf52e3eb27d1c07aa3b1"
LOCK = "4e49c711741a9715e3c52039fdebfecf65a94c25ecc2a3f3ebffe9b0c7618c20"
LOCAL = timezone(timedelta(hours=3))


def count():
    path=PRED/"jev.sqlite3"
    if not path.exists():
        return 0
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        config=json.loads(db.execute("SELECT metadata FROM settings").fetchone()[0])
        if (config["benchmark_sha256"]!=TARGET or config["authentication"]!="anonymous"
                or config["model"]!="jev-1.13-free" or config["free_only"] is not True):
            raise ValueError("Unexpected provider or input")
        return db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]


def record(status, http_status=None):
    n=count()
    now=datetime.now(LOCAL)
    detail=dict(status=status,timestamp=now.isoformat(),date=now.date().isoformat(),
                http_status=http_status,completed=n,remaining=2280-n,benchmark=TARGET)
    write_json(STATE,detail)
    with (ART/"jev_events.jsonl").open("a",encoding="utf8") as f:
        f.write(json.dumps(detail)+"\n")
    print(detail,flush=True)


def paused(state, today):
    return state.get("status")=="rate_limited" and state["date"]>=today


def manual_request(state, today, retry_event):
    """Consume only the specific rate-limit event named by an interactive request."""
    if retry_event is None:
        return False
    if not (paused(state, today) and state["date"] == today and state.get("http_status") == 429
            and state.get("timestamp") == retry_event and state.get("benchmark") == TARGET):
        raise ValueError("The specified Jev event is no longer current")
    return True


def execute(retry_event=None):
    old=json.loads(STATE.read_text(encoding="utf8")) if STATE.exists() else {}
    today=datetime.now(LOCAL).date().isoformat()
    manual=manual_request(old,today,retry_event)
    if paused(old,today) and not manual:
        print("Rate limited. Next check on the next local day.",flush=True)
        return
    if (sha256(WORK/"protocol/phase2_lock.json")!=LOCK or sha256(FOLDER/"test.jsonl")!=TARGET
            or sha256(PROJECT/"protocol/phase2_lock.json")!=LOCK):
        raise ValueError("Unexpected study or sample")
    for root in (WORK,PROJECT):
        lock=json.loads((root/"protocol/phase2_lock.json").read_text(encoding="utf8"))
        for name,h in lock["files"].items():
            if name.startswith(("robustness/","scripts/","protocol/")) and sha256(root/name)!=h:
                raise ValueError("Code or protocol drift")
    if count()==2280 and (PRED/"jev.meta.json").exists() and (PRED/"jev.jsonl").exists():
        print("Jev already complete")
        return
    # Do not inherit any API credential, even if installed for another project.
    os.environ.pop("OPENCODE_API_KEY",None)
    packages=Path.home()/"PycharmProjects/TurkishSentimentComparison/.venv/Lib/site-packages"
    args=SimpleNamespace(action="llm",split="test",system="jev",limit=2280,
                         morph_packages=packages,release=True,out=BASE,allow_online=True)
    record("manual_resume" if manual else "running")
    os.chdir(WORK)
    try:
        run(args)
    except RequestFailure as e:
        if e.http_status==429:
            record("rate_limited",429)
            return
        record("connection_error" if e.http_status is None else "provider_error",e.http_status)
        raise
    except Exception:
        record("stopped")
        raise
    finally:
        os.chdir(PROJECT)
    if count()!=2280:
        raise ValueError("Incomplete Jev cache")
    record("complete")


def main():
    import msvcrt
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorized-free-only",action="store_true",required=True)
    parser.add_argument("--retry-event", help="Timestamp of the exact 429 event to retry by user request")
    args=parser.parse_args()
    ART.mkdir(exist_ok=True,parents=True)
    with (ART/"jev.lock").open("a+b") as guard:
        guard.seek(0)
        msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        try:
            execute(args.retry_event)
        finally:
            guard.seek(0)
            msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)


if __name__=="__main__":
    main()
