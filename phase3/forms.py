"""Validate both submissions, keeping form consistency separate from rater provenance."""
import argparse
from collections import Counter
from pathlib import Path

from phase3.coverage import require
from phase3.prepare import OUT, ROOT, DEST, WORK, read
from robustness.common import sha256, write_json, write_rows
from scripts.phase2_review import checked_rows, reconcile


def summarize(provenance):
    audit=checked_rows(WORK/ROOT,"audit.jsonl")
    submissions=[OUT/f"denetim_v2_{who}_525.json" for who in "AB"]
    intake=read(DEST/"intake.json")
    for p in submissions:
        require(intake["originals"][p.as_posix()]==sha256(p)==sha256(WORK/p),"Submission changed")
    outputs,total=reconcile(audit,[read(p) for p in submissions])
    total["forms"]=total.pop("reviewers")
    total.update(provenance=provenance, independent_review_confirmed=provenance=="independent",
                 inputs=[sha256(p) for p in submissions], panel_sha256=sha256(WORK/ROOT/"audit.jsonl"),
                 agreed=sum(a==b for d in outputs for a,b in zip(*d["decisions"])),
                 eligible=sum(d["eligible"] for d in outputs))
    for role in ("main","diagnostic"):
        rows=[(r,d) for r,d in zip(audit,outputs,strict=True) if r["role"]==role]
        use=[(r,d) for r,d in rows if d["eligible"]]
        total[role].update(
            labels=Counter(d["consensus"] for _,d in use),
            source_labels=Counter(r["label"] for r,_ in use),
            source_agreement=sum(r["label"]==d["consensus"] for r,d in use),
            kinds=Counter(r.get("kind","main") for r,_ in use),
            disagreed_by_label=Counter(a+" / "+b for _,d in rows for a,b in zip(*d["decisions"]) if a!=b),
            quality={k:[Counter(d["checks"][i][k] for _,d in rows) for i in (0,1)]
                     for k in ("meaning","valid")})
    # Store descriptive results independently of the double-human directory.
    folder=DEST/"forms"/provenance
    if (folder/"decisions.jsonl").exists():
        from robustness.common import read_rows
        require(read_rows(folder/"decisions.jsonl")==outputs,"Different archived decisions")
    else:
        write_rows(folder/"decisions.jsonl",outputs)
    total["decisions_sha256"]=sha256(folder/"decisions.jsonl")
    write_json(folder/"summary.json",total)
    print(folder,total["agreed"],"matching sentiment answers,",total["eligible"],"eligible pairs")
    return total


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provenance", choices=["unconfirmed","independent","single","joint","assisted"])
    summarize(parser.parse_args().provenance)
