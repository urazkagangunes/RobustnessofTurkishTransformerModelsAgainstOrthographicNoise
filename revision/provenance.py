"""Audit public versus local file contents without attributing unrecorded transformations."""
from pathlib import Path
import sys, re, csv
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from robustness.common import LABELS, sha256, write_json, read_rows, rng
from robustness.leakage import fingerprint
from robustness.data import normalized
from scripts.phase2_sources import exclusions, rows
from scripts.phase2_panel import safe, pack, select_main, SELECTION
from scripts.prepare_transfer import external_rows, independent, propose
from scripts.phase2_benchmark import DATA, BUNDLE
from phase5.study import require, WORK, ROOT

DEST=Path('results/revision')
def collapse(s):
    return re.sub(r"\s+"," ",s.strip())
def counts(seq):
    c=Counter(seq)
    return dict(rows=sum(c.values()),**{k:c[k] for k in LABELS},invalid=sum(n for k,n in c.items() if k not in LABELS))

def main(folder,public):
    fixed=folder/"TRSAv1_fixed.csv"
    origin=folder/"TRSAv1.csv"
    dev=folder/"combined_sentiment.csv"
    fsm=Path("data/upstream/fsmtsa.csv")
    require(sha256(public)=="9a4ed0fdb4ae45f2d16322d9b459b4e924c39b2c18c43c29378adc417d966589","Wrong public snapshot")
    with public.open(encoding='utf8',newline='') as stream:
        it=csv.reader(stream)
        require(next(it)==['id','score','review'],"Unexpected public schema")
        raw=[(collapse(s),l.lower().strip()) for i,l,s in it]
    local=list(rows(fixed))
    rawlocal=list(rows(origin))
    development=list(rows(dev))
    require([r for r in rawlocal if r[1] in LABELS]==local,"Local fix needs reinspection")
    direct=Counter(raw)&Counter(local)
    no_comma=[r for r in raw if "," not in r[0]]
    require(sum(direct.values())==133227,"Changed whitespace-normalized matches")
    seq=SequenceMatcher(None,no_comma,local,autojunk=False)
    op=Counter()
    for action,i,j,u,v in seq.get_opcodes():
        op[action+"-public"]+=j-i
        op[action+"-fixed"]+=v-u
        if action=="replace" and j-i==v-u:
            op["replacement_same_label"]+=sum(a[1]==b[1] for a,b in zip(no_comma[i:j],local[u:v]))
    checks={f.name:sha256(f) for f in (public,origin,fixed,dev,fsm)}
    def hits(name):
        data=read_rows(WORK/ROOT/(name+".jsonl"))
        return sum((t["text"],t["label"]) in direct for t in data)
    output=dict(sha256=checks,exact_public_pairs_after_whitespace=sum(direct.values()),
                public_with_comma=len(raw)-len(no_comma),alignment_after_omitting_comma_for_diagnosis_only=op,
                matches_in_main=hits("main"),matches_in_diagnostic=hits("diagnostic"))
    devkeys={normalized(t) for t,y in development}
    output["development_overlap_unique_normalized"]={
        "raw_public":len(devkeys & {normalized(x) for x,y in raw}),
        "fixed":len(devkeys & {normalized(x) for x,y in local}),
        "fsm":len(devkeys & {normalized(x["text"]) for z in ("train","validation_clean","test_clean") for x in read_rows(DATA/(z+".jsonl"))})}
    steps={}
    for name,records in (("public",raw),("local",rawlocal),("fixed",local),("development",development)):
        steps[name]=counts(y for t,y in records)
    base,blocked=exclusions(folder,DATA,BUNDLE,fsm)
    ok=list(external_rows(fixed))
    steps["eligible"]=counts(y for t,y in ok)
    candidates=[dict(text=t,label=y,corrected=z) for t,y in ok if (z:=propose(t))!=t]
    def summarize(name,L):steps[name]=counts(r["label"] for r in L)
    summarize("screen",candidates)
    kept=[r for r in candidates if not any(fingerprint(r[k]) in blocked for k in ("text","corrected"))]
    summarize("unblocked",kept)
    pools=defaultdict(set)
    options={}
    for r in kept:
        h=fingerprint(r["text"])
        pools[h].add(r["label"])
        options.setdefault(h,r)
    distinct=[options[k] for k in sorted(pools) if len(pools[k])==1]
    summarize('unique_nonconflicting',distinct)
    screened=safe(distinct)
    summarize('contact_screen',screened)
    filtered=independent(screened,base)
    summarize("families",filtered)
    selected=pack(select_main(filtered,765),'main')
    require(selected==read_rows(WORK/ROOT/"main.jsonl"),"Panel replay failed")
    summarize('main',selected)
    summarize('random_audit',rng(SELECTION,'audit').sample(selected,120))
    summarize('diagnostic',read_rows(WORK/ROOT/"diagnostic.jsonl"))
    output["stages"]=steps
    DEST.mkdir(exist_ok=True,parents=True)
    write_json(DEST/"lineage.json",output)
    print(steps,output["matches_in_main"],output["matches_in_diagnostic"],op,output["development_overlap_unique_normalized"])

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
