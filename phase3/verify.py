"""Audit final predictions independently from the scorer and the analysis module."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from math import isclose
from pathlib import Path
from statistics import mean, stdev

from phase3.coverage import check_inputs, require
from phase3.prepare import DEST, WORK, OUT, read, EXPECTED_LOCK
from robustness.common import LABELS, read_rows, sha256, write_json
from scripts.phase2_benchmark import DATA, BUNDLE, ARM, ROOT, model_root, panel_name
from scripts.phase2_lock import LOCK
from scripts.seed_metrics import expected_runs, GRID
from scripts.score_probes import SEEDS


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check_num(actual, expected, key):
    require(isclose(float(actual), expected, abs_tol=1e-11, rel_tol=0),f"Mismatch in {key}")


def macro(count):
    total = sum(count.values())
    require(total > 0, "Empty confusion matrix")
    per_class = []
    for c in range(3):
        den = sum(count[c,k]+count[k,c] for k in range(3))
        per_class.append(2*count[c,c]/den if den else 0.0)
    return mean(per_class), sum(count[k,k] for k in range(3))/total


def panel_inputs(split):
    refs = defaultdict(list)
    if split=="test":
        for r in read_rows(WORK/DATA/"test.jsonl"):
            refs[panel_name(r)].append((r["row_id"],r["group_id"],LABELS.index(r["label"])))
        return refs, sha256(WORK/DATA/"test.jsonl")
    for name in ("main","diagnostic"):
        for r in read_rows(WORK/ROOT/(name+".jsonl")):
            refs["external/"+name].append((r["row_id"],r["group_id"],LABELS.index(r["label"])))
    return refs,sha256(WORK/ROOT/"manifest.json")


def check_one(path, refs, projected):
    counts, base, cursors = defaultdict(Counter), defaultdict(Counter), Counter()
    plain, extra = {}, {}
    n=0
    with path.open(encoding="utf8") as f:
        for line in f:
            r=json.loads(line)
            panel,i,g,y,u,v=(r[k] for k in ("panel","row_id","group","truth","base","pred"))
            require(all(type(z) is int and 0<=z<3 for z in (y,u,v)), "Illegal label")
            require(panel!="external/provisional", "Old pilot entry")
            n+=1
            if panel not in refs:
                require(panel.startswith(("matched/","morph/","negated/")) and "original" in refs,
                        "Unexpected panel")
                require(plain.get(i)==(g,y,u), "Different baseline or identity in diagnostic")
                require((panel,i) not in extra,"Duplicate diagnostic row")
                extra[panel,i]=v
            else:
                require(cursors[panel] < len(refs[panel])
                        and refs[panel][cursors[panel]]==(i,g,y), "Source, label or group mismatch")
                cursors[panel]+=1
                if panel=="original":
                    require(u==v and i not in plain, "Invalid baseline")
                    plain[i]=(g,y,v)
                elif panel.startswith("grid/"):
                    require(plain.get(i)==(g,y,u), "Changed original prediction")
                if projected is not None and (panel,i) in projected:
                    require(projected.pop((panel,i))==LABELS[v], "Wrong prediction on shared sample")
            counts[panel][y,v]+=1
            base[panel][y,u]+=1
    require(not projected and all(cursors[k]==len(v) for k,v in refs.items()), "Incomplete predictions")
    recorded = table(path.with_suffix(".csv"))
    summary={r["panel"]:r for r in recorded}
    require(len(recorded)==len(summary) and not set(counts)-set(summary),"Missing summary panel")
    result={}
    for k,x in counts.items():
        f1,acc=macro(x)
        expected=summary[k]
        require(int(expected["n"])==sum(x.values()),"Wrong denominator")
        check_num(expected["f1"],f1,"macro-F1")
        check_num(expected["accuracy"],acc,"accuracy")
        check_num(expected["base_f1"],macro(base[k])[0],"base macro-F1")
        result[k]=f1
    return result,n


def projection(folder, model, seed, sample, digest):
    file=folder/"shared"/"predictions"/f"{model}-{seed}.jsonl"
    meta=read(file.with_suffix(".meta.json"))
    require(meta["projected_sha256"]==sha256(file) and meta["source_sha256"]==digest and
            meta["benchmark_sha256"]==sha256(folder/"shared/test.jsonl"),"Projection hash mismatch")
    entries=read_rows(file)
    values={r["example_id"]:r["prediction"] for r in entries}
    require(len(entries)==len(values)==len(sample),"Missing projection")
    return {(panel_name(x),x["row_id"]):values[x["example_id"]] for x in sample}


def verify_review(folder):
    official=folder/"review.csv"
    human=DEST/"forms/independent"
    summary=read(human/"summary.json")
    require(summary["independent_review_confirmed"], "Missing independent review confirmation")
    for name in ("summary.json","decisions.jsonl"):
        require(sha256(OUT/"double"/name)==sha256(WORK/OUT/"double"/name),"Staged review mismatch")
    require(summary["decisions_sha256"]==sha256(OUT/"double/decisions.jsonl"),"Review changed")
    trial=table(human/"sensitivity.csv")
    require(len(trial)==270 and all(x.pop("provenance")=="independent" for x in trial),
            "Incorrect reference provenance")
    require(trial==table(official),"Direct row join and benchmark disagree")
    prev=DEST/"forms/preconfirmation"
    if prev.exists():
        for file in prev.glob("*.csv"):
            require(sha256(file)==sha256(folder/file.name), "Primary estimate changed since confirmation")
    result=dict(review_sha256=sha256(official),decisions_sha256=summary["decisions_sha256"],
                submission_sha256=summary["inputs"],checked_rows=len(trial),
                status="confirmed independent by researcher",source_analysis_unchanged=prev.exists())
    target=DEST/"verified_review.json"
    if target.exists():
        require(read(target)==result,"Review audit has changed")
    else:
        write_json(target,result)
    print("Review matched",len(trial),"rows with separately joined labels")


def verify(split, *, scores_only=False):
    coverage=check_inputs()
    require(coverage==read(DEST/"coverage.json"),"Previously recorded counts changed")
    lock=read(LOCK)
    require(sha256(LOCK)==EXPECTED_LOCK,"Wrong lock")
    folder=DEST/"evaluation"/split
    refs,signature=panel_inputs(split)
    subset=None
    if split=="test" and not scores_only:
        path=folder/"shared/test.jsonl"
        require(sha256(path)==coverage["shared"]["sha256"],"Shared sample selection changed")
        subset=read_rows(path)
    results, sums, records={}, {}, 0
    models=expected_runs(SEEDS)
    paths={folder/"scores"/f"{m}-{s}"/(a+".jsonl") for m,a,s in models}
    require(set((folder/"scores").glob("*/*.jsonl"))==paths,"Prediction inventory differs")
    for m,a,s in sorted(models):
        path=folder/"scores"/f"{m}-{s}"/(a+".jsonl")
        meta=read(path.with_suffix(".meta.json"))
        regime=next((regime for regime,arm in ARM.items() if arm==a),"clean")
        require((m,a,s,regime,split)==tuple(meta[k] for k in ("encoder","arm","seed","regime","split")),
                "Incorrect score metadata")
        digest=sha256(path)
        require(meta["benchmark"]==signature and meta["bundle"]==sha256(WORK/BUNDLE/"manifest.json")
                and digest==meta["predictions_sha256"],"Data, prediction or bundle digest mismatch")
        if m!="char-svm":
            weight=model_root(m)/f"{m}-{regime}-{s}"/"best/model.safetensors"
            require(meta["weights"]==lock["weights"][weight.as_posix()],"Weights changed")
        projected=projection(folder,m,s,subset,digest) if subset is not None and a=="A" else None
        values,n=check_one(path,refs,projected)
        records+=n
        results[m,a,s]=values
        sums[path.relative_to(folder).as_posix()]=digest
    if scores_only:
        print(split, len(sums),"prediction files independently checked",records,"records")
        return
    overview=read(folder/"audit.json")
    require(overview["split"]==split and overview["arms"]==27 and overview["files"]==81
            and overview["contrasts"]==23,"Incomplete analysis")
    estimates={}
    for m,a in {(m,a) for m,a,s in models}:
        panels=GRID if split=="test" else ["external/main"]
        values=[mean(results[m,a,s][k] for k in panels) for s in SEEDS]
        estimates[m,a]=mean(values),stdev(values)
    for row in table(folder/"conditions.csv"):
        m,a,p=(row[k] for k in ("model","arm","panel"))
        if p.startswith("changed/"):
            continue
        values=[results[m,a,s][p] for s in SEEDS]
        check_num(row["f1"],mean(values),"mean")
        check_num(row["sd"],stdev(values),"sample SD")
    if split=="test":
        for r in table(folder/"grid.csv"):
            value,sd=estimates[r["model"],r["arm"]]
            check_num(r["grid_f1"],value,"grid")
            check_num(r["grid_sd"],sd,"grid SD")
    tests=table(folder/"tests.csv")
    require(len(tests)==23 and len({(r["model"],r["contrast"]) for r in tests})==23,"Missing tests")
    for r in tests:
        m=r["model"]
        left,right=r["contrast"].split("-")
        check_num(r["delta"],estimates[m,left][0]-estimates[m,right][0],"contrast")
        require(int(r["groups"])==(899 if split=="test" else 765) and int(r["draws"])==10000
                and 0<float(r["p"])<=float(r["p_holm"])<=1 and float(r["low"])<=float(r["high"]),
                "Invalid test statistics")
    report=dict(split=split,protocol_sha256=EXPECTED_LOCK,benchmark=signature,files=len(sums),
                records=records,arms=len(estimates),seeds=list(SEEDS),predictions=sums,
                projections=12 if subset else 0,aggregate_files={f.name:sha256(f) for f in sorted(folder.glob("*.csv"))
                                                                if f.name!="review.csv"})
    if split=="external" and (OUT/"double").exists():
        require(overview["review_available"], "Human review was not included")
        verify_review(folder)
    target=DEST/f"verified_{split}.json"
    if target.exists():
        require(read(target)==report,"Previously verified output changed")
    else:
        write_json(target,report)
    print(split,"verified",len(sums),"files",records,"rows",len(estimates),"arms",len(tests),"contrasts")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split",choices=["test","external"])
    parser.add_argument("--scores-only",action="store_true")
    args=parser.parse_args()
    verify(args.split,scores_only=args.scores_only)
