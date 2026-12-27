"""Paired, post hoc sensitivity: change only adjacent duplicate insertions."""
from pathlib import Path
import math, json, os
from collections import Counter, defaultdict
from robustness.common import rng, read_rows, sha256, write_json, LABELS, verify_files
from robustness.noise import TOKEN, ALPHABET, eligible
from robustness.transfer import lower, lexicon, Corrector, common_probes, protected_change, edits, recase
from scripts.phase2_benchmark import DATA, BUNDLE, MODEL_NAMES, score, panel_name
from phase3.prepare import WORK, EXPECTED_LOCK
from phase5.study import require

DEST=Path("results/revision")
MORPH=Path(os.environ.get("MORPH_PACKAGES","../TurkishSentimentComparison/.venv/Lib/site-packages"))
def grid():
    data=read_rows(DATA/"test.jsonl")
    require(sha256(DATA/"test.jsonl")==sha256(WORK/DATA/"test.jsonl"),"Internal test changed")
    orig={r["row_id"]:r["text"] for r in data if r["kind"]=="clean"}
    cells=defaultdict(list)
    counts=defaultdict(Counter)
    sources=set()
    for r in data:
        if r["kind"]!="insert": continue
        key=r["row_id"]
        text=orig[key]
        rate=r["rate"]
        gen=rng("noise-v1",1729,key,"insert")
        words=[m for m in TOKEN.finditer(text) if eligible(m[0],"insert")]
        gen.shuffle(words)
        n=math.floor(len(words)*rate/100+gen.random())
        require(n==r["edited_words"],"Edit count changed")
        changes=[]
        c=counts[rate]
        for m in words[:n]:
            w=m[0]
            j=gen.randrange(1,len(w)-2)
            a=gen.choice(ALPHABET.replace(w[j].lower(),""))
            if w.isupper(): a=a.upper()
            patched=a
            c["edits"]+=1
            if a in w[j-1:j+1]: c["exact"]+=1
            if lower(a) in lower(w[j-1:j+1]):
                c["lower_adjacent"]+=1
                if a==w[j] or (a==w[j-1] and j>1): c["admissible_repeat"]+=1
                candidates=[x for x in ALPHABET if x not in lower(w[j-1:j+1])]
                new=rng("posthoc-insertion-v1",1729,key,m.start()+j).choice(candidates)
                patched=recase("A",new) if w.isupper() else new
                require(lower(patched) not in lower(w[j-1:j+1]),"New collision")
            changes.append((m.start()+j,a,patched))
        before=after=text
        for j,a,b in sorted(changes,reverse=True):
            before=before[:j]+a+before[j:]
            after=after[:j]+b+after[j:]
        require(before==r["text"],"Could not reproduce original condition")
        if before!=after:
            sources.add(key)
            c["rows"]+=1
            cells[panel_name(r)].append((key,r["group_id"],LABELS.index(r["label"]),text,after))
    require(len(sources)==104 and sum(map(len,cells.values()))==192,"Changed intervention population")
    return dict(cells),orig,dict(grid=counts,unique_sources=len(sources))

def audit(orig):
    rows=read_rows(DATA/"train.jsonl")
    train={r["row_id"]:r["text"] for r in rows}
    counted={}
    for name in ("random","empirical","noascii"):
        cs=[]
        for seed in (42,43,44):
            count=0
            for r in read_rows(BUNDLE/f"{name}-{seed}.jsonl"):
                if r["kind"]!="insert": continue
                i=r["offset"]
                s=train[r["row_id"]]
                t=r["text"]
                require(s==t[:i]+t[i+1:] and lower(t[i]) not in lower(s[i-1:i+1]),"Training collision")
                count+=1
            cs.append(count)
        counted[name]=cs
    matched=0
    for k,t in orig.items():
        v=common_probes({"row_id":k,"text":t})
        if not v: continue
        i=rng("matched-v1",k).choice(list(edits(t)))
        u=v["insert"]
        require(u[:i]+u[i+1:]==t and lower(u[i]) not in lower(t[i-1:i+1]),"Matched collision")
        matched+=1
    fix=Corrector(lexicon(rows))
    valid=set(json.loads((BUNDLE/"valid.json").read_text(encoding="utf8")))
    raw,final=Counter(),Counter()
    for r in read_rows(BUNDLE/"dev.jsonl"):
        for m in TOKEN.finditer(r["text"]):
            w=lower(m[0])
            hit=fix.candidate(w)
            if not hit: continue
            target,kind=hit
            raw[kind]+=1
            if protected_change(w,target,valid): continue
            final[kind]+=1
            if kind in ["repeat","insert"]:
                flags=[w[j] in (w[j-1],w[j+1]) for j in range(1,len(w)-1) if w[:j]+w[j+1:]==target]
                require(flags and all(k==(kind=="repeat") for k in flags),"Detector ambiguity")
    require(sum(raw.values())==697 and sum(final.values())==386 and matched==1447,"Unexpected counts")
    return dict(training_insertions=counted,matched=matched,training_adjacent=0,matched_adjacent=0,
                development_before=raw,development_after=final)

def run():
    lock=Path("protocol/phase2_lock.json")
    require(sha256(lock)==EXPECTED_LOCK,"Protocol changed")
    verify_files(DATA,"test.jsonl","train.jsonl")
    cells,orig,meta=grid()
    meta.update(audit(orig))
    DEST.mkdir(exist_ok=True,parents=True)
    write_json(DEST/"insertions.json",meta)
    print(meta,flush=True)
    import hashlib
    signature=hashlib.sha256(json.dumps(cells,sort_keys=True).encode()).hexdigest()
    print("Checking the 36 fixed encoder weights before local inference",flush=True)
    for file,h in json.loads(lock.read_text(encoding="utf8"))["weights"].items():
        require(sha256(file)==h,"Bad checkpoint "+file)
    score(cells,DEST/"rerun","posthoc-no-adjacent",MODEL_NAMES,MORPH,signature)
    print("Completed collision sensitivity",flush=True)

if __name__=="__main__": run()
