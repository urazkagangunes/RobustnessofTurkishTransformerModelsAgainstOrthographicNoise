"""Compare labels on matched items without presenting unconfirmed forms as human raters."""
import argparse
import numpy as np

from phase3.forms import summarize
from phase3.prepare import DEST, ROOT, WORK, read
from phase3.coverage import require
from robustness.common import LABELS, read_rows, sha256, write_csv
from scripts.phase2_analysis import aligned, review_scores
from scripts.score_probes import MODEL_NAMES, SEEDS
from scripts.seed_metrics import expected_runs


def report(provenance):
    summary=summarize(provenance)
    folder=DEST/"forms"/provenance
    info=read(DEST/"verified_external.json")
    refs={d["row_id"]:d["consensus"] for d in read_rows(folder/"decisions.jsonl") if d["eligible"]}
    expected,subsets,output={ },[],[]
    for role in ("main","diagnostic"):
        rows=read_rows(WORK/ROOT/(role+".jsonl"))
        key="external/"+role
        expected[key]=[(r["row_id"],r["group_id"],LABELS.index(r["label"])) for r in rows]
        selected=[i for i,r in enumerate(rows) if r["row_id"] in refs]
        require(len(selected)==summary[role]["eligible"],"Review identities differ")
        for kind in (["all"] if role=="main" else ["all","delete","insert","repeat"]):
            keep=[i for i in selected if kind=="all" or rows[i]["kind"]==kind]
            n=summary[role]["n"] if kind=="all" else sum(r["kind"]==kind for r in rows)
            labels=[LABELS.index(refs[rows[i]["row_id"]]) for i in keep]
            subsets.append((key,kind,n,np.array(keep,dtype=int),np.array(labels,dtype=int)))
    base=DEST/"evaluation/external"
    for model in MODEL_NAMES:
        for arm in sorted({a for m,a,s in expected_runs(SEEDS) if m==model}):
            combined=[]
            for s in SEEDS:
                f=base/"scores"/f"{model}-{s}"/(arm+".jsonl")
                require(sha256(f)==info["predictions"][f.relative_to(base).as_posix()],"Predictions changed")
                combined.append(aligned(f,expected))
            values={k:np.stack([p[k] for p in combined],axis=1) for k in expected}
            for item in review_scores(model,arm,subsets,expected,values):
                if item["reference"]=="human" and not summary["independent_review_confirmed"]:
                    item["reference"]="form_agreement"
                output.append(dict(provenance=provenance,**item))
    require(len(output)==270,"Missing form sensitivity scores")
    write_csv(folder/"sensitivity.csv",list(output[0]),output)
    print("Form comparison",provenance,len(output),"rows, primary panel unchanged")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provenance",choices=["unconfirmed","independent","single","joint","assisted"])
    report(parser.parse_args().provenance)
