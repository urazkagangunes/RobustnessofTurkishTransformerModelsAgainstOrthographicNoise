"""Read-only progress and integrity inspection. Never print model inputs or answers."""
from collections import Counter
from contextlib import closing
import json
import sqlite3

from phase4.jev import FOLDER, LOCK, PRED, PROJECT, STATE, TARGET, WORK
from robustness.common import LABELS, INVALID, read_rows, sha256
from robustness.llm import parse_label
from scripts.phase2_benchmark import LLMS, families, SETTINGS


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def require(ok,message):
    if not ok:
        raise ValueError(message)


def sample():
    require(sha256(WORK/"protocol/phase2_lock.json")==LOCK,"Wrong study")
    require(sha256(FOLDER/"test.jsonl")==TARGET,"Wrong sample")
    require(sha256(PROJECT/SETTINGS)==load(WORK/"protocol/phase2_lock.json")["files"][SETTINGS.as_posix()],
            "Different inference plan")
    rows=read_rows(FOLDER/"test.jsonl")
    units=families(rows,"test")
    originals=[x["clean",0] for x in units.values()]
    require(len(rows)==3900 and len({r["text"] for r in rows})==2280 and
            len({r["group_id"] for r in originals})==300 and
            Counter(r["label"] for r in originals)==dict.fromkeys(LABELS,100),"Wrong coverage")
    return rows


def validate_response(model,pin,raw,answer):
    require(raw["model"]==pin["response_model"],"Unexpected response model")
    if model=="jev":
        usage=raw["usage"]
        require(type(usage["cost"]) in (int,float) and usage["cost"]==0 and
                usage["opencode"]["billing_source"]=="free","Unverified free usage")
        expected=raw["choice"] if raw["choice"] in LABELS else INVALID
    else:
        usage=raw
        expected=parse_label(raw["content"])
    require(expected==answer,"Raw and stored labels differ")
    return usage


def inspect(model,rows):
    name="bilge-gguf" if model=="bilge" else model
    pin=load(PROJECT/SETTINGS)[name]
    dbfile=PRED/(model+".sqlite3")
    dest=PRED/(model+".jsonl")
    result=dict(system=name,completed=0,total=2280,invalid_distinct=0,invalid_rows=0,stopped_at_limit=0,
                max_prompt_tokens=0,max_output_tokens=0,finished=False)
    if not dbfile.exists():
        require(not dest.exists(),"Missing request log")
        return result
    allowed={r["text"] for r in rows}
    answers={}
    with closing(sqlite3.connect(dbfile.as_uri()+"?mode=ro",uri=True,timeout=10)) as db:
        cfg,=db.execute("SELECT metadata FROM settings").fetchall()
        settings=json.loads(cfg[0])
        require(settings["benchmark_sha256"]==TARGET and settings["split"]=="test","Wrong cache")
        for key,value in pin.items():
            if key!="response_model":
                require(key in settings and settings[key]==value,f"{name}: different {key}")
        for text,label,stored in db.execute("SELECT text,label,raw FROM predictions"):
            require(text in allowed and text not in answers,"Unrecognized or repeated input")
            raw=json.loads(stored)
            usage=validate_response(model,pin,raw,label)
            answers[text]=label
            result["invalid_distinct"]+=int(label==INVALID)
            result["stopped_at_limit"]+=int(raw.get("done_reason")=="length")
            for field,k in (("max_prompt_tokens","input_tokens"),("max_output_tokens","output_tokens")):
                result[field]=max(result[field],usage.get(k) or 0)
    result.update(completed=len(answers),invalid_rows=sum(answers.get(r["text"])==INVALID for r in rows))
    if len(answers)==2280 and dest.exists() and dest.with_suffix(".meta.json").exists():
        expected=[dict(example_id=r["example_id"],prediction=answers[r["text"]]) for r in rows]
        require(read_rows(dest)==expected,"Export mismatch")
        meta=load(dest.with_suffix(".meta.json"))
        require(meta==dict(settings,requests=2280,response_model=pin["response_model"]),"Metadata mismatch")
        result.update(finished=True,prediction_sha256=sha256(dest))
    return result


def progress():
    rows=sample()
    results=[inspect(k,rows) for k in LLMS]
    for row in results:
        print(row["system"],str(row["completed"])+"/2280","invalid",row["invalid_distinct"],
              "max tokens",row["max_prompt_tokens"],row["max_output_tokens"],
              "complete" if row["finished"] else "open")
    if STATE.exists():
        info=load(STATE)
        print("Jev",info["status"],info["timestamp"],info["http_status"])
    return results


if __name__=="__main__":
    progress()
