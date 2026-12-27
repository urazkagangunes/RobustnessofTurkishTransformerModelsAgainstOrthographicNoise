"""Reduce paired runs to anonymous per-group counts. Never export text or source identifiers."""
from pathlib import Path
from collections import Counter
import csv, json, hashlib
import shutil
import numpy as np
from robustness.common import read_rows, sha256, write_json, LABELS
from phase5.run import load_results
from phase5.study import inputs, panels, labels, predictions, MAIN, DIAG, MODELS, PANELS, GRID, MATCHED, SEEDS, arms, require, WORK, ROOT, read, SHARED, panel_name
from revision.insertions import grid, DEST

BUNDLE=DEST/"counts"
def grouped(v, g):
    keys,index=np.unique(g,return_inverse=True)
    totals=np.zeros((len(keys),*v.shape[1:]),np.int32)
    np.add.at(totals,index,v)
    require(totals.min()>=0 and totals.max()<256,"Unexpected count")
    return totals.astype('uint8')

def matrices(y,p,g,mask=None):
    # rows x seed x arm x condition x actual x predicted
    require(p.ndim==4 and p.min()>=0 and p.max()<3,"Invalid supervised labels")
    a=y[:,None,None,None]*3+p
    result=np.eye(9,dtype=np.uint8)[a]
    if mask is not None: result*=mask[:,None,None,:,None]
    return grouped(result.reshape(*a.shape,3,3),g)

def transitions(before,after,y,g):
    x,z=before==y[:,None,None],after==y[:,None,None]
    flags=np.stack([x&z,(~x)&(~z)&(before==after),x&~z,~x&z,(~x)&(~z)&(before!=after)],-1)
    require(np.all(flags.sum(-1)==1),"Incomplete transitions")
    return grouped(flags,g)

def corrected(model,refs,data,cells):
    indices={k:{r[0]:i for i,r in enumerate(refs[k])} for k in cells}
    expected={(k,r[0]):r[1:3] for k,rows in cells.items() for r in rows}
    digest=hashlib.sha256(json.dumps(cells,sort_keys=True).encode()).hexdigest()
    revised={}
    for arm in arms(model):
        buf={k:data[arm][k][:,:,1].copy() for k in cells}
        for j,seed in enumerate(SEEDS):
            base=DEST/"rerun/scores"/f"{model}-{seed}"
            path=base/(arm+".jsonl")
            meta=read(base/(arm+".meta.json"))
            require(meta["benchmark"]==digest and meta["predictions_sha256"]==sha256(path)
                    and (meta["arm"],meta["encoder"],meta["seed"])==(arm,model,seed),"Rerun metadata mismatch")
            seen=set()
            for r in read_rows(path):
                k,h=r["panel"],r["row_id"]
                i=indices[k][h]
                require((k,h) not in seen and tuple(expected[k,h])==(r["group"],r["truth"]),"Rerun pairing error")
                require(r["base"]==data[arm][k][i,j,0],"Unexpected original-input prediction change")
                buf[k][i,j]=r["pred"]
                seen.add((k,h))
            require(seen==set(expected),"Missing replacement")
        revised[arm]=np.stack([buf[k] for k in cells],axis=-1)
    return np.stack([revised[a] for a in arms(model)],axis=2)

def main():
    BUNDLE.mkdir(parents=True,exist_ok=True)
    tables=load_results()
    decisions,_=inputs()
    refs,masks,probes=panels()
    cells,_,_=grid()
    cells={k:cells[k] for k in GRID if k in cells}
    # Signature uses sorted JSON keys, so this reordering only changes the column layout.
    require(len(cells)==3,"Insertion cells")
    matched_refs=refs['test'][MATCHED[0]]
    require(all(matched_refs==refs["test"][k] for k in MATCHED),"Not paired")
    matched_y,matched_g=labels(matched_refs)
    ext=refs["external"]
    lock=read(Path("protocol/phase2_lock.json"))
    groups={"policies":{m:list(arms(m)) for m in MODELS},"conditions":list(PANELS),
            "matched":["original",*MATCHED],"seeds":SEEDS,"classes":LABELS,
            "grid_order":["original",*GRID],"insertions":list(cells),"external":["proposal","raw"],
            "pairs":[["A","D"],["A","guard"],["D","guard"],["B","C"]],
            "transition_types":["same_correct","same_incorrect","harmed","helped","changed_incorrect"],
            "joint_bins":["both_correct","neither_correct","lost","gained"],
            "guard_bins":["D_harm_blocked","D_harm_retained","D_gain_blocked","D_gain_retained"]}
    write_json(BUNDLE/'layout.json',groups)
    engine=Path('phase5/inference.py').read_text(encoding='utf8')
    anchor='from phase5.study import BOOT, SWAP, DRAWS, require'
    require(anchor in engine,'Unexpected inference interface')
    (BUNDLE/'inference.py').write_text(engine.replace(anchor,
        'BOOT, SWAP, DRAWS = 20261222, 20261223, 10000\ndef require(ok,message):\n    if not ok: raise ValueError(message)'),encoding='utf8')
    shutil.copyfile(Path(__file__).with_name('replay.py'),BUNDLE/'replay.py')
    shutil.copyfile('results/phase5/contrasts.csv',BUNDLE/'contrasts.csv')
    write_json(BUNDLE/'checkpoints.json',dict(checkpoints=lock["weights"],environment=lock["environment"],
        model_files={p:h for p,h in lock["files"].items() if "/best/" in p or p.endswith("/metadata.json")},
        code={p:h for p,h in lock["files"].items() if p.endswith(".py")}))
    human={}
    for role,panel in (("main",MAIN),("diagnostic",DIAG)):
        dec={r["row_id"]:r for r in decisions if r["role"]==role and r["eligible"]}
        ix=np.array([i for i,(key,*_) in enumerate(ext[panel]) if key in dec])
        truth=np.array([LABELS.index(dec[ext[panel][i][0]]["consensus"]) for i in ix])
        require(len(ix)==(93 if role=="main" else 43),"Unexpected reviewed population")
        human[role]=ix,truth
    shared=read_rows(SHARED/'test.jsonl')
    families={(r["row_id"],panel_name(r)):r for r in shared}
    roots=[r for r in shared if panel_name(r)=="original"]
    gold=np.array([LABELS.index(r["label"]) for r in roots])
    order=[[families[r["row_id"],k]["example_id"] for k in GRID] for r in roots]
    systems={}
    for name in (*MODELS,"llama","bilge-gguf","deepseek","gpt-oss","jev"):
        allpred=[]
        for f in ([f"{name}-{s}" for s in SEEDS] if name in MODELS else [name.removesuffix("-gguf")]):
            lookup={r["example_id"]:LABELS.index(r["prediction"]) for r in read_rows(SHARED/"predictions"/(f+".jsonl"))}
            allpred.append([[lookup[k] for k in seq] for seq in order])
        # A fixed response is broadcast only to align it with the supervised seeds.
        x=np.stack(allpred,1)
        systems[name]=matrices(gold,np.broadcast_to(x,(300,3,12))[:,:,None,:],[r["group_id"] for r in roots])[:,:,0]
    np.savez_compressed(BUNDLE/"shared.npz",**systems)
    shutil.copyfile("results/phase5/shared_tests.csv",BUNDLE/"shared_tests.csv")
    for m in MODELS:
        print("Checking archived predictions and reducing",m,flush=True)
        test=predictions("test",m,refs["test"])
        external=predictions("external",m,ext)
        if m=="char-svm":
            for data in (test,external):
                require(all((v[:,0:1,:]==v).all() for v in data['A'].values()),"SVM A differs by seed")
        out={}
        y,g=labels(refs["test"]["original"])
        grid_pred=np.stack([np.stack([test[a][k][:,:,1] for k in PANELS],2) for a in arms(m)],2)
        out['internal']=matrices(y,grid_pred,g)
        keep=np.column_stack([masks[k] for k in GRID])
        out['changed']=matrices(y,grid_pred[:,:,:,1:],g,keep)
        out['changed_baseline']=matrices(y,np.broadcast_to(grid_pred[:,:,:,:1],grid_pred[:,:,:,1:].shape),g,keep)
        new=corrected(m,refs['test'],test,cells)
        out['replacement']=matrices(y,new,g)
        my,mg=matched_y,matched_g
        pred={a:np.stack([test[a][MATCHED[0]][:,:,0]]+[test[a][k][:,:,1] for k in MATCHED],axis=2)
              for a in ("A","B","C","D","guard")}
        kept={a:(x==my[:,None,None]).all(2) for a,x in pred.items()}
        for a,hit in kept.items():
            require(all(np.array_equal(test[a][k][:,:,0],pred[a][:,:,0]) for k in MATCHED),
                    "Original prediction differs between matched conditions")
            row,=[r for r in tables["joint"] if r["model"]==m and r["arm"]==a]
            require(hit.shape==(1447,3) and abs(hit.mean()-float(row["all_correct"]))<1e-12,
                    "Joint accuracy differs from archived results")
        out["transitions"]=np.stack([transitions(pred[a],pred[b],my,mg) for a,b in groups["pairs"]],2)
        def joint(a,b):
            x,z=kept[a],kept[b]
            return grouped(np.stack([x&z,~x&~z,x&~z,~x&z],-1),mg)
        out["joint"]=np.stack([joint(a,b) for a,b in groups["pairs"]],2)
        ar,ds,gu=[pred[k]==my[:,None,None] for k in ("A","D","guard")]
        out["guard"]=grouped(np.stack([ar&~ds&gu,ar&~ds&~gu,~ar&ds&~gu,~ar&ds&gu],-1),mg)
        for role,panel in (("main",MAIN),("diagnostic",DIAG)):
            y,g=labels(ext[panel])
            p=np.stack([external[a][panel] for a in arms(m)],axis=2)
            if role=="main":
                out["external"]=matrices(y,p,g)
                # Preserve the original within-stratum draw order using integer positions only.
                out["stratum_order"]=np.stack([np.unique(g,return_inverse=True)[1][y==c] for c in range(3)])
            # Independent dense group indices within each cohort. No original IDs.
            ix,h=human[role]
            for ref,t in [('source',y[ix]),('consensus',h)]:
                out[role+'_'+ref]=matrices(t,p[ix,:,:,1:],g[ix])
        np.savez_compressed(BUNDLE/(m+'.npz'),**out)
    print("Paired group files complete",flush=True)

if __name__=='__main__':main()
