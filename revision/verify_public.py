"""Audit selection against prior inputs via an independent Jaccard implementation."""
from pathlib import Path
import csv,sys
import numpy as np
from revision.public_panel import prior,panel,BASE,PLAN,PUB
from robustness.common import LABELS,sha256
from robustness.data import normalized
from robustness.leakage import fingerprint,matches
from scripts.prepare_transfer import propose
from phase5.study import require

def main(folder):
    base,blocked=prior(folder)
    rows=panel()
    require(sha256(PUB)==PLAN["public_sha256"],"Changed source file")
    with PUB.open(encoding='utf-8-sig',newline='') as f:
        orig={(r['review'].strip(),r['score'].strip().lower()) for r in csv.DictReader(f)}
    for r in rows:
        x=r['text']
        require((x,r['label']) in orig and propose(x)==r['corrected'] and int(',' in x)==r['comma']
                and int(propose(x)!=x)==r['hit'],"Changed public row")
    left=sorted(set(map(normalized,base)))
    right=sorted({normalized(r[k]) for r in rows for k in ('text','corrected')})
    require(not (set(left)&set(right)) and all(fingerprint(r[k]) not in blocked for r in rows
                for k in ('text','corrected')),'Prior match')
    for w,t in [(3,.5),(4,.5),(0,.7)]:
        require(matches(left,right,w,t)==0,"Near-duplicate prior group")
    print('Verified exclusions, source labels and strata')
    z=np.load(BASE/'public.npz',allow_pickle=False)
    require(np.array_equal(z['y'],[LABELS.index(r['label']) for r in rows]),'Label order')
    with (BASE.parent/'replicated/public_scores.csv').open(encoding='utf8',newline='') as f:
        tab=list(csv.DictReader(f))
    for i,a in enumerate(PLAN['policies']):
        for j,s in enumerate(PLAN['seeds']):
            k='A' if a in ('D','guard') else a
            require(np.array_equal(z['pred'][:,j,i],np.load(BASE/f'{s}-{k}.npz')[a]),'Policy order')
            for panelid,key in enumerate(('main_all','challenge_all')):
                ix=z['flags'][:,0]==panelid
                y=z['y'][ix]
                v=z['pred'][ix,j,i]
                macro=np.mean([2*np.sum((y==c)&(v==c))/(np.sum(y==c)+np.sum(v==c)) for c in range(3)])
                row,=[r for r in tab if r['panel']==key and r['arm']==a]
                require(abs(float(row['seed_'+str(s)])-macro)<1.e-12,'Public score mismatch')
    print("Verified all 30 public arm-by-seed scores")
if __name__=='__main__':main(Path(sys.argv[1]))
