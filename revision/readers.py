"""Descriptive checks on archived judgments, including pairs outside strict consensus."""
from pathlib import Path
from collections import Counter
import csv, re
import numpy as np
from phase5.study import inputs, panels, predictions, labels, MAIN, DIAG, MODELS, LABELS, require, write, sha256
from phase5.inference import Groups, estimate
from revision.insertions import DEST
from robustness.common import read_rows
from phase5.study import WORK,ROOT

def main():
    decisions,_=inputs()
    refs=panels()[0]['external']
    output=[]
    flow=[]
    transitions=[]
    for role,panel in [('main',MAIN),('diagnostic',DIAG)]:
        data=[d for d in decisions if d['role']==role]
        counts=Counter(d['status'] for d in data)
        lookup={r[0]:r[2] for r in refs[panel]}
        flow.append(dict(role=role,n=len(data),preserved=counts['preserved'],uncertain=counts['uncertain'],
                         disagree=counts['disagree'],retained=sum(int(r['eligible']) for r in data)))
        for v in (0,1):
            for label in LABELS:
                tab=Counter(d["decisions"][v][0] for d in data if lookup[d["row_id"]]==LABELS.index(label))
                transitions.append(dict(role=role,reader=v+1,source=label,**{k:tab[k] for k in (*LABELS,"uncertain")}))
    require(len(decisions)==175,"Missing reviewed pairs")
    write(DEST,'review_flow',flow)
    write(DEST,'reader_transitions',transitions)
    public=Path("tmp/TRSAv1-public.csv")
    require(sha256(public)=="9a4ed0fdb4ae45f2d16322d9b459b4e924c39b2c18c43c29378adc417d966589","Wrong release")
    with public.open(encoding='utf8',newline='') as f:
        original={(re.sub(r"\s+"," ",r["review"].strip()),r["score"].strip().lower()) for r in csv.DictReader(f)}
    matching={r["row_id"] for r in read_rows(WORK/ROOT/"main.jsonl") if (r["text"],r["label"]) in original}
    require(len(matching)==763,'Public matches')
    for m in MODELS:
        ext=predictions("external",m,refs)
        for role,panel in [('main',MAIN),('diagnostic',DIAG)]:
            items={d["row_id"]:d for d in decisions if d["role"]==role}
            y,g=labels(refs[panel])
            sel=[(i,items[r[0]]) for i,r in enumerate(refs[panel]) if r[0] in items]
            certain=[(i,d) for i,d in sel if all(x[0] in LABELS for x in d["decisions"])]
            def run(tag,ix,truth):
                group=Groups(g[ix])
                s={a:group.score(truth,ext[a][panel][ix,:,1:]) for a in ('A','B','C','E','D','guard')}
                d=s['C'].draws[:,0]-s['B'].draws[:,0]
                output.append(dict(model=m,role=role,reference=tag,n=len(ix),
                    **{k:int(np.sum(truth==i)) for i,k in enumerate(LABELS)},
                    **{a:z.mean[0] for a,z in s.items()},**estimate(s['C'].mean[0]-s['B'].mean[0],d)))
            ix=[i for i,d in sel]
            run('all_audited_source',ix,y[ix])
            ix=[i for i,d in certain]
            run("common_raw_source",ix,y[ix])
            for v in (0,1):
                run("common_raw_reader_"+str(v+1),ix,np.array([LABELS.index(d['decisions'][v][0]) for i,d in certain]))
            if role=="main":
                ix=[i for i,r in enumerate(refs[panel]) if r[0] in matching]
                run('public_pair_match',ix,y[ix])
    write(DEST,'reader_sensitivity',output)
    print(flow)
if __name__=='__main__':main()
