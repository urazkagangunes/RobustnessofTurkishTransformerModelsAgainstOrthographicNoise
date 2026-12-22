"""Prepare two offline, single-item blind reviews and validate returned decisions."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from robustness.common import ENCODERS, LABELS, read_rows, rng, sha256 as file_hash, write_atomic, write_csv, write_json, write_rows
from robustness.transfer import check_bundle

OPTIONS=(*LABELS,"uncertain")


def packets(rows, reviewer):
    first, second, key = [], [], {}
    gen = rng("natural-audit-v1",reviewer)
    ordered = list(rows)
    gen.shuffle(ordered)
    for row in ordered:
        sides=["text","corrected"]
        gen.shuffle(sides)
        if row["text"] == row["corrected"]:
            raise ValueError("Expected distinct views")
        for side,session in zip(sides,(first,second)):
            ident = sha256(f"{reviewer}|{row['row_id']}|{side}|{row[side]}".encode()).hexdigest()[:24]
            if ident in key:
                raise ValueError("Duplicate item")
            key[ident]=(row["row_id"],side)
            session.append(dict(id=ident,text=row[side]))
    # The largest possible displacement is 24 positions within a block.
    for start in range(0,len(second),25):
        chunk=second[start:start+25]
        gen.shuffle(chunk)
        second[start:start+25]=chunk
    items=first+second
    identity=sha256(json.dumps(items,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:24]
    return dict(reviewer=reviewer,form=identity,items=items),key


def prepare(rows,root):
    template=Path(__file__).with_name("external_review.html").read_text(encoding="utf-8")
    for name in ("A","B"):
        packet,_=packets(rows,name)
        payload=json.dumps(packet,ensure_ascii=False).replace("<",r"\u003c").replace(">",r"\u003e")
        content=template.replace("/*PACKET*/null",payload)
        dest=root/f"denetim_{name}.html"
        if dest.exists() and dest.read_text(encoding="utf-8")!=content:
            raise ValueError("Different form exists. Choose a new output folder.")
        write_atomic(dest,lambda f:f.write(content))
        print(dest,len(packet["items"]))


def decisions(rows, name, result):
    packet,key=packets(rows,name)
    if result.get("reviewer")!=name or result.get("form")!=packet["form"]:
        raise ValueError(f"Reviewer/form mismatch: {name}")
    answers=result["answers"]
    if set(answers)!=set(key) or any(a not in OPTIONS for a in answers.values()):
        raise ValueError(f"Missing, invalid or extra answers: {name}")
    return {key[k]:v for k,v in answers.items()}


def resolve(rows,a,b):
    votes=[decisions(rows,n,d) for n,d in zip(("A","B"),(a,b))]
    matrix=Counter((v,votes[1][k]) for k,v in votes[0].items())
    total=sum(matrix.values())
    obs=sum(matrix[v,v] for v in OPTIONS)/total
    expected=sum(sum(matrix[v,u] for u in OPTIONS)*sum(matrix[u,v] for u in OPTIONS)
                 for v in OPTIONS)/total**2
    flags=Counter()
    outcomes=[]
    for r in rows:
        pair=[[v[r["row_id"],s] for s in ("text","corrected")] for v in votes]
        labels={x for p in pair for x in p}
        if "uncertain" in labels:
            status="uncertain"
        elif pair[0]!=pair[1]:
            status="disagree"
        elif len(labels)>1:
            status="changed"
        else:
            status="preserved"
        flags[status]+=1
        outcomes.append(dict(row_id=r["row_id"],decisions=pair,status=status,
                             consensus=pair[0][0] if status=="preserved" else None))
    stats=dict(n_items=total,pairs=len(rows),counts=flags,reviewers=2,agreement=obs,
               kappa=(obs-expected)/(1-expected) if expected<1 else None,
               includes_uncertain_as_category=True)
    return outcomes,stats


def resolve_single(rows,a):
    votes=decisions(rows,"A",a)
    flags=Counter()
    outcomes=[]
    for row in rows:
        pair=[votes[row["row_id"],view] for view in ("text","corrected")]
        status=("uncertain" if "uncertain" in pair else
                "preserved" if pair[0]==pair[1] else "changed")
        flags[status]+=1
        outcomes.append(dict(row_id=row["row_id"],decisions=[pair],status=status,
                             consensus=pair[0] if status=="preserved" else None))
    return outcomes,dict(n_items=len(votes),pairs=len(rows),counts=flags,reviewers=1,
                         agreement=None,kappa=None)


def rescore(outcomes, output, root, bundle, *, paired=False):
    """Independent secondary analysis without touching provisional reference labels."""
    import numpy as np
    from scripts.score_transfer import scores
    from scripts.summarize_transfer import comparison
    from scripts.review_summary import matched_scores
    panel={r["row_id"]:LABELS.index(r["consensus"]) for r in outcomes if r["status"]=="preserved"}
    source={r["row_id"]:LABELS.index(r["label"]) for r in read_rows(bundle/"external.jsonl")}
    if set(panel.values()) != set(range(3)):
        raise ValueError("Insufficient class coverage for secondary scores")
    table,contrast,matched,comparisons=[],[],[],[]
    for model in ("char-svm",*ENCODERS):
        for_arm,original={},{}
        for f in sorted((root/"scores").glob(f"{model}-*/*.meta.json")):
            meta=json.loads(f.read_text(encoding="utf-8"))
            arm,seed=meta["arm"],meta["seed"]
            path=f.with_name(arm+".jsonl")
            if (meta["split"]!="validation" or meta["bundle"]!=file_hash(bundle/"manifest.json")
                    or meta["predictions_sha256"]!=file_hash(path)):
                raise ValueError("Prediction/benchmark mismatch")
            raw_items=[r for r in read_rows(path)
                   if r["panel"]=="external/provisional" and r["row_id"] in panel]
            if ([r["row_id"] for r in raw_items]!=list(panel) or
                    any(r["truth"]!=source[r["row_id"]] for r in raw_items)):
                raise ValueError("Source ID or label mismatch in external panel")
            if meta["encoder"]!=model or seed in original.get(arm,{}):
                raise ValueError("Unexpected or duplicate model run")
            original.setdefault(arm,{})[seed]=raw_items
            items=[dict(r,truth=panel[r["row_id"]]) for r in raw_items]
            for_arm.setdefault(arm,{})[seed]=items
            y=np.array([r["truth"] for r in items])
            raw=scores(y,np.array([r["pred"] for r in items]))[0]
            corrected=scores(y,np.array([r["base"] for r in items]))[0]
            table.append(dict(model=model,arm=arm,seed=seed,pairs=len(panel),
                              raw_f1=raw,corrected_f1=corrected,drop=corrected-raw))
        if paired:
            for reference,runs in (("source",original),("consensus",for_arm)):
                metrics,deltas=matched_scores(model,runs,reference)
                matched.extend(metrics)
                comparisons.extend(deltas)
        for a,b in (("C","B"),("D","A"),("G","A")):
            if a in for_arm and b in for_arm:
                common=sorted(for_arm[a].keys() & for_arm[b].keys())
                if common:
                    metric=comparison([for_arm[a][s] for s in common],[for_arm[b][s] for s in common])
                    contrast.append(dict(model=model,contrast=a+"-"+b,seeds=" ".join(map(str,common)),**metric))
    if table:
        write_csv(output/"consensus_scores.csv",list(table[0]),table)
    if contrast:
        write_csv(output/"consensus_contrasts.csv",list(contrast[0]),contrast)
    if matched:
        write_csv(output/"matched_scores.csv",list(matched[0]),matched)
    if comparisons:
        write_csv(output/"matched_contrasts.csv",list(comparisons[0]),comparisons)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle",type=Path,default=Path("data/transfer_v2"))
    ap.add_argument("--out",type=Path,default=Path("outputs/dis-denetim-v1"))
    human=ap.add_mutually_exclusive_group()
    human.add_argument("--answers",type=Path,nargs=2,metavar=("A","B"))
    human.add_argument("--single",type=Path,metavar="A",help="One rater only, no inter-rater claims")
    ap.add_argument("--runs",type=Path,default=Path("results/six_v1"))
    args=ap.parse_args()
    check_bundle(args.data,args.bundle)
    rows=read_rows(args.bundle/"external.jsonl")
    if args.answers or args.single:
        if args.single:
            outcomes,stats=resolve_single(rows,json.loads(args.single.read_text(encoding="utf-8-sig")))
            target=args.out/"single"
        else:
            from scripts.review_summary import review_profile
            outcomes,stats=resolve(rows,*(json.loads(p.read_text(encoding="utf-8-sig")) for p in args.answers))
            target=args.out/"double"
            profile=review_profile(rows,outcomes)
            profile["answers_sha256"]={k:file_hash(p) for k,p in zip(("A","B"),args.answers)}
            write_json(target/"review_profile.json",profile)
        write_rows(target/"decisions.jsonl",outcomes)
        write_json(target/"agreement.json",stats)
        print(stats)
        rescore(outcomes,target,args.runs,args.bundle,paired=bool(args.answers))
    else:
        prepare(rows,args.out)
