"""Aggregate archived measurements. Only counts and summaries feed the review bundle."""
import csv,json
from collections import Counter
from pathlib import Path
import numpy as np
from robustness.common import LABELS,sha256,read_rows,write_json,write_csv,verify_files
from robustness.noise import TOKEN,KINDS,variants
from robustness.transfer import lexicon,Corrector,protected_change,lower
from scripts.prepare_transfer import analyze
from phase5.study import require,inputs,panels,predictions,MAIN,labels,MODELS,MATCHED
from revision.insertions import DATA,BUNDLE,MORPH,DEST
from revision.reduce import matrices
from phase5.run import load_results

def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def tab(p):
    with Path(p).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def folding():
    fix=Corrector(lexicon(read_rows(DATA/"train.jsonl")))
    valid=set(read(BUNDLE/"valid.json"))
    hist=Counter()
    for r in read_rows(BUNDLE/"dev.jsonl"):
        for w in TOKEN.findall(r['text']):
            w=lower(w)
            match=fix.candidate(w)
            if not match: continue
            target,k=match
            if k=='ascii' and not protected_change(w,target,valid):
                n=sum(x!=y for x,y in zip(w,target,strict=True))
                require(n>0,'Empty restoration')
                hist[n]+=1
    require(sum(hist.values())==291,'Unexpected folding count')
    return dict(histogram=dict(sorted(hist.items())),multiple=sum(hist.values())-hist[1],
                restored=sum(k*v for k,v in hist.items()))

def validation():
    manifest=verify_files(DATA,'validation.jsonl','test.jsonl','validation_clean.jsonl','test_clean.jsonl')
    audit=read("results/audit_v2_human/audit.json")
    chk=read("results/audit_v2_human/checks.json")
    require(sha256(chk['input'])==chk['input_sha256']==audit['source_sha256'],'Workbook change')
    for split in ('validation','test'):
        grid={r['example_id']:r for r in read_rows(DATA/(split+'.jsonl'))}
        replay=list(variants(read_rows(DATA/(split+'_clean.jsonl')),split,manifest['noise_seed']))
        require(len(grid)==len(replay)==20293 and all(grid[r['example_id']]['text']==r['text']
                for r in replay),'Grid replay failed')
        if split=='validation': val=grid
    pairs=tab('results/audit_v2_human/paired_labels.csv')
    rows=[val[r['example_id']] for r in pairs]
    require(len(pairs)==len({r['group_id'] for r in rows})==180,'Audit groups')
    dist=Counter((r['kind'],r['rate'],r['label']) for r in rows)
    require(len(dist)==36 and set(dist.values())=={5},'Audit balance')
    require(all(val[r['row_id']+'/clean/0']['text']!=r['text'] for r in rows),'Unchanged audit pair')
    same=sum(r['label_a']==r['label_b'] and r['label_a'] in LABELS for r in pairs)
    agree=sum(r['label_a']==v['label'] for r,v in zip(pairs,rows,strict=True))
    require(same==180 and agree==152,'Audit outcomes')
    tok=read('results/validation_noise_audit/summary.json')
    require(tok['validation_sha256']==sha256(DATA/'validation.jsonl'),'Tokenization file')
    texts=sorted({r['text'] for r in val.values()})
    from scripts.validation_noise_audit import encode
    a,ma=encode('berturk',texts)
    b,mb=encode('electra',texts)
    require(a==b and len(a)==11867 and ma==tok['berturk'] and mb==tok['electra'],'Tokenization mismatch')
    return dict(seed=manifest['noise_seed'],replayed_per_split=len(grid),validation_groups=len(pairs),
                preserved=same,source_agreement=agree,tokenizer_distinct=len(a),id_mismatches=0,
                berturk=ma,electra=mb)

def readers(ref,decisions):
    source,_=labels(ref[MAIN])
    items={d['row_id']:d for d in decisions if d['role']=='main'}
    pairs=[(i,items[r[0]]) for i,r in enumerate(ref[MAIN]) if r[0] in items]
    certain=[(i,d) for i,d in pairs if all(x[0] in LABELS for x in d["decisions"])]
    keep=[(i,d) for i,d in pairs if d['eligible']]
    require(len(keep)==93 and len(certain)==113,'Reviewed cohort')
    p=predictions('external','berturk',ref)
    out=[]
    for name,group,label in [('source93',keep,None),('consensus93',keep,'consensus'),
                            ('source113',certain,None),('reader1',certain,0),('reader2',certain,1)]:
        ix=[i for i,d in group]
        if label is None: y=source[ix]
        elif label=='consensus':y=np.array([LABELS.index(d['consensus']) for i,d in group])
        else:y=np.array([LABELS.index(d['decisions'][label][0]) for i,d in group])
        for a in ('A','B','C','D','guard'):
            pred=p[a][MAIN][ix,:,1]
            scores=[]
            for c in range(3):
                scores.append((2*((pred==c)&(y[:,None]==c)).sum(0)/((pred==c).sum(0)+(y==c).sum())).mean())
            out.append(dict(reference=name,n=len(y),arm=a,negative=int((y==0).sum()),neutral=int((y==1).sum()),
                positive=int((y==2).sum()),neg_f1=scores[0],neu_f1=scores[1],pos_f1=scores[2],
                macro=np.mean(scores),accuracy=(pred==y[:,None]).mean()))
    write_csv(DEST/'reader_classes.csv',list(out[0]),out)

def main():
    archive=load_results()
    evidence=dict(folding=folding(),validation=validation())
    print(evidence,flush=True)
    primary,=[r for r in archive['contrasts'] if r['split']=='external' and r['contrast']=='C-B' and r['model']=='berturk']
    seed=np.array([float(primary['seed_'+str(i)]) for i in (42,43,44)])
    evidence['leave_out_seed']={str(i):np.delete(seed,i-42).mean() for i in (42,43,44)}
    decisions,_=inputs()
    refs,_,probes=panels()
    readers(refs['external'],decisions)
    truth,g=labels(refs['test'][MATCHED[0]])
    require(all(refs['test'][k]==refs['test'][MATCHED[0]] for k in MATCHED),'Pairing')
    edits=[]
    for (r,v),(key,group,y) in zip(probes,refs['test'][MATCHED[0]],strict=True):
        require(r['row_id']==key,'Probe order')
        src=TOKEN.findall(r["text"])
        row=[]
        for k in KINDS:
            dest=TOKEN.findall(v[k])
            changes=[(u,w) for u,w in zip(src,dest,strict=True) if u!=w]
            require(len(changes)==1,'Multiple changed words')
            row.append(lower(changes[0][1]))
        edits.append(row)
    valid=analyze({w for row in edits for w in row},MORPH)[1]
    known=np.array([[w in valid for w in row] for row in edits])
    evidence['recognized']=dict(zip(KINDS,known.sum(0).tolist()))
    evidence['none_recognized']=int((~known.any(1)).sum())
    print('Edited words with morphological analyses',evidence['recognized'],flush=True)
    arrays={}
    for model in MODELS:
        test=predictions("test",model,refs['test'])
        pred=np.stack([np.stack([test[a][k][:,:,1] for k in MATCHED],-1) for a in 'BC'],2)
        arrays[model]=matrices(truth,pred,g)
        arrays[model+'_unrecognized']=matrices(truth,pred,g,~known)
    np.savez_compressed(DEST/'matched.npz',**arrays)
    write_json(DEST/'evidence.json',evidence)
    print('Verified archived study inputs')
if __name__=='__main__':main()
