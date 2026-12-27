"""Apply the frozen comparison to completed models, keeping local and full runs distinct."""
from collections import Counter, defaultdict
from statistics import mean
import os
from pathlib import Path
import shutil
import subprocess
import sys

from phase4.jev import ART, FOLDER, LOCK, PRED, PROJECT, STATE, TARGET, WORK
from phase4.status import inspect, load, require, sample
from phase3.verify import table, check_num
from robustness.common import LABELS, INVALID, read_rows, sha256, write_csv, write_json
from scripts.phase2_benchmark import LOCAL, panel_name
from scripts.score_probes import MODEL_NAMES, SEEDS
from scripts.seed_metrics import GRID


def metrics(y, pred):
    """Independent macro-F1 calculation with invalid responses charged as missed labels."""
    require(len(y)==len(pred)>0 and set(y)<=set(LABELS) and set(pred)<=set((*LABELS,INVALID)),
            "Prediction coverage")
    actual,proposed=Counter(y),Counter(pred)
    hits=Counter(yi for yi,pi in zip(y,pred,strict=True) if yi==pi)
    per_label=[2*hits[k]/(actual[k]+proposed[k]) if actual[k]+proposed[k] else 0.0 for k in LABELS]
    return mean(per_label),sum(hits.values())/len(y)


def compute(rows,paths):
    """Group repeated inputs by source. Never mix predictions from different training seeds."""
    cells=defaultdict(list)
    for i,r in enumerate(rows):
        cells[panel_name(r)].append(i)
    require(set(cells)=={"original",*GRID},"Wrong grid")
    clean={rows[i]["row_id"]:i for i in cells["original"]}
    require(len(clean)==300 and all(len(idx)==300 for idx in cells.values()),"Unbalanced cells")
    totals=defaultdict(list)
    raw=[]
    for file in paths:
        meta=load(file.with_suffix(".meta.json"))
        system=meta["system"]
        require(meta["benchmark_sha256"]==TARGET and meta["split"]=="test","Wrong sample metadata")
        preds=read_rows(file)
        mapping={p["example_id"]:p["prediction"] for p in preds}
        require(len(mapping)==len(preds)==len(rows),"Wrong output length")
        p=[mapping[r["example_id"]] for r in rows]
        pred_by_text={}
        for text,label in zip((r["text"] for r in rows),p,strict=True):
            require(pred_by_text.setdefault(text,label)==label,"Inconsistent duplicated input")
        for cell,ids in cells.items():
            y=[rows[i]["label"] for i in ids]
            pred=[p[i] for i in ids]
            ref=[clean[rows[i]["row_id"]] for i in ids]
            diff=[i for i,j in zip(ids,ref) if rows[i]["text"]!=rows[j]["text"]]
            f1,accuracy=metrics(y,pred)
            changed_f1=changed_base=changed_flip=None
            if diff:
                targets=[rows[i]["label"] for i in diff]
                before=[p[clean[rows[i]["row_id"]]] for i in diff]
                after=[p[i] for i in diff]
                changed_f1=metrics(targets,after)[0]
                changed_base=metrics(targets,before)[0]
                changed_flip=mean(a!=b for a,b in zip(before,after))
            rec=dict(system=system,seed=meta["seed"],panel=cell,n=len(ids),f1=f1,
                     accuracy=accuracy,invalid=pred.count(INVALID),changed=len(diff),
                     flips=mean(p[i]!=p[j] for i,j in zip(ids,ref)),
                     changed_f1=changed_f1,changed_baseline=changed_base,changed_flip=changed_flip)
            totals[system,cell].append(rec)
            raw.append(rec)
    return totals,raw


def check_tables(folder,rows,files):
    summaries=table(folder/"comparison.csv")
    conditions=table(folder/"conditions.csv")
    tests=table(folder/"shared_tests.csv")
    ref,per_seed=compute(rows,files)
    by_system={r["system"]:r for r in summaries}
    require(len(summaries)==len(by_system) and set(ref)=={(r["system"],r["panel"]) for r in conditions}
            and len(conditions)==len(ref)==13*len(by_system),"Invalid panel coverage")
    for r in conditions:
        runs=ref[r["system"],r["panel"]]
        require(len(runs)==int(by_system[r["system"]]["seeds"]) and int(r["n"])==300
                and int(r["groups"])==300,"Invalid seed or group count")
        for key in ("f1","accuracy","flips"):
            check_num(r[key],mean(x[key] for x in runs),key)
        base=mean(x["f1"] for x in ref[r["system"],"original"])
        check_num(r["drop"],base-float(r["f1"]),"drop")
        check_num(r["base_f1"],base,"reference score")
        require(int(r["invalid"])==sum(x["invalid"] for x in runs),"Invalid count mismatch")
    for system,r in by_system.items():
        require(int(r["sources"])==int(r["common_n"])==300,"Unexpected tokenizer coverage")
        check_num(r["common_clean"],float(r["clean"]),"clean coverage")
        check_num(r["common_noisy"],float(r["noisy"]),"noisy coverage")
        check_num(r["clean"],mean(x["f1"] for x in ref[system,"original"]),"clean")
        check_num(r["noisy"],mean(mean(x["f1"] for x in ref[system,k]) for k in GRID),"noisy")
        require(int(r["invalid"])==sum(x["invalid"] for x in per_seed if x["system"]==system),
                "Invalid summary count")
    require(len(tests)==len(by_system)-1 and
            {r["contrast"] for r in tests}=={m+"-berturk" for m in by_system if m!="berturk"},
            "Incomplete comparisons")
    for r in tests:
        model=r["contrast"].removesuffix("-berturk")
        check_num(r["delta"],float(by_system[model]["noisy"])-float(by_system["berturk"]["noisy"]),"effect")
        require(int(r["groups"])==300 and int(r["draws"])==10000 and
                0<float(r["p"])<=float(r["p_holm"])<=1 and float(r["low"])<=float(r["high"]),
                "Unexpected significance calculation")
    check_holm(tests)
    write_csv(folder/"seed_diagnostics.csv",list(per_seed[0]),per_seed)
    return len(by_system)


def check_holm(tests):
    # Holm always retains the original family of eight, including a pending service.
    previous=0.0
    for i,r in enumerate(sorted(tests,key=lambda x:float(x["p"]))):
        previous=min(1.,max(previous,(8-i)*float(r["p"])))
        check_num(r["p_holm"],previous,"Holm")


def copy_checked(src,dst):
    if not dst.is_file():
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dst)
    require(sha256(src)==sha256(dst),f"Existing comparison input differs: {dst.name}")


def compare():
    rows=sample()
    progress={m:inspect(m,rows) for m in (*LOCAL,"jev")}
    require(all(progress[m]["finished"] for m in LOCAL),"Incomplete local LLMs")
    full=progress["jev"]["finished"]
    if not full:
        require(STATE.exists() and any(x["status"]=="rate_limited" for x in read_rows(ART/"jev_events.jsonl")),
                "Missing Jev without documented access constraint")
    selected=(*LOCAL,"jev") if full else LOCAL
    base=ART/("full" if full else "local")
    folder=base/"test/shared"
    verification=load(STAGE_VERIFICATION)
    require(verification["protocol_sha256"]==LOCK and verification["projections"]==12,"Invalid controls")
    copies=[]
    for model in MODEL_NAMES:
        for seed in SEEDS:
            name=f"{model}-{seed}"
            meta=load(PRED/(name+".meta.json"))
            require(meta["source_sha256"]==verification["predictions"][f"scores/{name}/A.jsonl"]
                    and meta["projected_sha256"]==sha256(PRED/(name+".jsonl")),"Wrong A predictions")
            copies.append(name)
    copies.extend(selected)
    paths=[]
    for name in copies:
        dest=folder/"predictions"/(name+".jsonl")
        for ext in (".jsonl",".meta.json"):
            copy_checked(PRED/(name+ext),dest.with_suffix(ext))
        paths.append(dest)
    copy_checked(FOLDER/"test.jsonl",folder/"test.jsonl")
    cmd=[sys.executable,"-B","-X","utf8","-u","-m","scripts.phase2_benchmark",
         "compare","--split","test","--release","--out",str(base),"--morph-packages",
         str(Path.home()/"PycharmProjects/TurkishSentimentComparison/.venv/Lib/site-packages")]
    if not full:
        write_json(base/"exclusions.json",{"jev":"access"})
        cmd+=["--exclusions",str(base/"exclusions.json")]
    env=dict(os.environ,HF_HUB_OFFLINE="1",TOKENIZERS_PARALLELISM="false",OMP_NUM_THREADS="4",
             MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",HF_HUB_DISABLE_TELEMETRY="1")
    subprocess.run(cmd,cwd=WORK,check=True,env=env)
    systems=check_tables(folder,rows,paths)
    require(systems==(9 if full else 8),"Unexpected system count")
    audit=load(folder/"comparison_audit.json")
    require(audit["digest"]==TARGET and audit["split"]=="test"
            and audit["excluded"]==({} if full else {"jev":"access"})
            and sorted(audit["files"].values())==sorted(sha256(p) for p in paths),
            "Comparison inputs differ")
    out=dict(scope="full" if full else "local",system_count=systems,source_groups=300,
             benchmark_sha256=TARGET,protocol_sha256=LOCK,selected={m:progress[m] for m in selected},
             controls_sha256=sha256(STAGE_VERIFICATION),
             audit_sha256=sha256(folder/"comparison_audit.json"),
             reports={p.name:sha256(p) for p in sorted(folder.glob("*.csv"))},
             files={p.name:sha256(p) for p in paths})
    write_json(base/"verified.json",out)
    from phase4.verify_inference import verify
    from phase4.report import generate
    verify(base)
    print("Report",generate(base))
    print("Verified",systems,"systems,",len(paths)*len(rows),"predictions",folder)


STAGE_VERIFICATION=PROJECT/"results/phase3/verified_test.json"

if __name__=="__main__":
    compare()
