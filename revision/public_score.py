"""Local prediction with nine locked checkpoints, before computing outcomes."""
import json,os
from pathlib import Path
import numpy as np
from robustness.common import LABELS,sha256,write_json
from scripts.phase2_benchmark import DATA,BUNDLE,valid_forms,model_root,documents,verify_run,score_model
from phase3.prepare import EXPECTED_LOCK
from phase5.study import require
from revision.public_panel import BASE,PLAN,panel

def main():
    rows=panel()
    source=Path("protocol/phase2_lock.json")
    require(sha256(source)==EXPECTED_LOCK,"Protocol mismatch")
    locks=json.loads(source.read_text(encoding='utf8'))
    model="berturk"
    texts=[r['text'] for r in rows]
    cells={'public':[(r['key'],r['key'],LABELS.index(r['label']),r['text'],r['text']) for r in rows]}
    packages=Path(os.environ['MORPH_PACKAGES']) if os.getenv("MORPH_PACKAGES") else None
    print('Morphology for',len(rows),'screen-blind and challenge reviews',flush=True)
    valid=valid_forms(cells,packages)
    raw,_=documents(cells,DATA,BUNDLE,False)
    full,maps=documents(cells,DATA,BUNDLE,True,valid_forms=valid)
    require(len(raw)==len(texts),'Nonunique raw inputs')
    targets=PLAN['policies']
    repaired=np.array([[maps[a][x]!=x for a in ('D','guard')] for x in texts],dtype=np.int8)
    require((repaired[:,1]<=repaired[:,0]).all(),'Guard coverage')
    panel_hash=sha256(BASE/'panel.jsonl')
    files={}
    codes={str(p):sha256(p) for p in map(Path,['revision/public_score.py','scripts/phase2_benchmark.py',
                 'scripts/score_transfer.py','robustness/transfer.py','scripts/prepare_transfer.py'])}
    for seed in PLAN['seeds']:
        for name,arm in [('clean','A'),('random','B'),('empirical','C')]:
            run=model_root(model)/f"{model}-{name}-{seed}"
            verify_run(run,model,name,seed,DATA,BUNDLE)
            weight=run/"best/model.safetensors"
            h=sha256(weight)
            require(locks["weights"][weight.as_posix()]==h,'Wrong weight')
            for file in (run/'best').glob('*'):
                if file.as_posix() in locks['files']:
                    require(locks['files'][file.as_posix()]==sha256(file),'Changed model configuration')
            dest=BASE/f"{seed}-{arm}.npz"
            rec=dest.with_suffix('.json')
            audit=dict(input=panel_hash,checkpoint=h,seed=seed,arm=arm,code=codes)
            if rec.exists():
                require(json.loads(rec.read_text(encoding='utf8'))==dict(audit,output=sha256(dest)),'Incompatible scores')
            else:
                print('Frozen BERTurk',arm,seed,flush=True)
                logits,lengths=score_model(run/'best',full if arm=='A' else raw,24,False,encoder=model,max_length=256)
                tags=['A','D','guard'] if arm=='A' else [arm]
                result={tag:np.array([int(logits[maps[tag if tag in ('D','guard') else 'raw'][x]].argmax())
                                      for x in texts],dtype=np.int8) for tag in tags}
                np.savez_compressed(dest,**result)
                write_json(rec,dict(audit,output=sha256(dest)))
            files[dest.name]=sha256(dest)
    y=np.array([LABELS.index(r['label']) for r in rows],np.int8)
    pred=np.full((len(y),3,len(targets)),-1,np.int8)
    for j,seed in enumerate(PLAN['seeds']):
        for arm in "ABC":
            with np.load(BASE/f"{seed}-{arm}.npz",allow_pickle=False) as z:
                for tag in z.files: pred[:,j,targets.index(tag)]=z[tag]
    require(pred.min()>=0 and pred.max()<3,'Predictions')
    for i,tag in enumerate(('D','guard')):
        keep=repaired[:,i]==0
        require(np.array_equal(pred[keep,:,targets.index(tag)],pred[keep,:,0]),'Changed prediction on identical text')
    # No text, row identifiers or tokens in the replay array.
    flags=np.array([[int(r['part']=='challenge'),r['comma'],r['hit']] for r in rows],np.int8)
    path=BASE/'public.npz'
    np.savez_compressed(path,y=y,pred=pred,flags=flags,repaired=repaired)
    write_json(BASE/'scoring.json',dict(plan_sha256=sha256(BASE/'plan.json'),panel_sha256=panel_hash,code=codes,
                archive_sha256=sha256(path),predictions=files,policies=targets,labels=list(LABELS)))
    print('Verified scores',pred.shape)
if __name__=='__main__':main()
