"""Reproduce public-file estimates and operation-specific matched contrasts offline."""
from pathlib import Path
import csv,os,json
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):os.environ[key]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
PRIVATE=not (HERE/'layout.json').exists()
if PRIVATE:
    from phase5.inference import Groups,estimate,BOOT,DRAWS,require
    ROOT=Path("results/revision")
else:
    from inference import Groups,estimate,BOOT,DRAWS,require
    ROOT=HERE
OUT=ROOT/'replicated'
ARMS=['A','B','C','D','guard']
PAIRS=['C-B','C-A','D-A','guard-D','guard-A']
def save(name,rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def f1(x):
    diag=x.diagonal(axis1=-2,axis2=-1)
    d=x.sum(-1)+x.sum(-2)
    return np.divide(2.*diag,d,out=np.zeros_like(d,dtype=float),where=d>0)

def operations():
    rows=[]
    g=Groups(np.arange(818))
    with np.load(ROOT/'matched.npz',allow_pickle=False) as data:
        for model in data.files:
            cm=data[model].astype(float)
            require(cm.shape==(818,3,2,4,3,3),'group dimensions')
            n=cm.sum((4,5))
            require(np.all(n==n[:,0:1,0:1,:]),'matched sources')
            point=f1(cm.sum(0)).mean(-1)
            draws=[]
            for i in range(0,g.draws,250):
                counts=(g.weights[i:i+250]@cm.reshape(len(cm),-1)).reshape(-1,*cm.shape[1:])
                draws.append(f1(counts).mean((1,-1)))
            draws=np.concatenate(draws)
            for i,k in enumerate(('ascii','delete','insert','repeat')):
                d=point[:,1,i]-point[:,0,i]
                rows.append(dict(model=model.split('_')[0],subset='unrecognized' if '_' in model else 'all',
                   operation=k,n=int(n[:,0,0,i].sum()),groups=int(np.count_nonzero(n[:,0,0,i])),
                   B=point[:,0,i].mean(),C=point[:,1,i].mean(),
                   **estimate(d.mean(),draws[:,1,i]-draws[:,0,i]),seed_42=d[0],seed_43=d[1],seed_44=d[2]))
    save('matched_operations',rows)
    print('Operation-specific paired estimates:',len(rows))

def patterns():
    path=ROOT/'public_patterns.npz'
    if PRIVATE:
        from robustness.common import sha256
        receipt=json.loads((ROOT/'public/scoring.json').read_text('utf8'))
        require(receipt['archive_sha256']==sha256(ROOT/'public/public.npz') and receipt['policies']==ARMS,'Scoring receipt')
        with np.load(ROOT/'public/public.npz',allow_pickle=False) as f:
            v=np.column_stack([f['y'],f['flags'],f['repaired'],f['pred'].reshape(len(f['y']),-1)])
        unique,mass=np.unique(v,axis=0,return_counts=True)
        np.savez_compressed(path,profiles=unique,mass=mass)
    with np.load(path,allow_pickle=False) as f:
        return f['profiles'].astype(int),f['mass'].astype(int)

def public():
    u,mass=patterns()
    require(u.shape[1]==21 and mass.sum()==3120,'Public sample')
    y,part,comma,screen,d,guard=u[:,:6].T
    pred=u[:,6:].reshape(-1,3,5)
    rng=np.random.default_rng(BOOT)
    output=[];scores=[];contrasts={}
    for p,name in enumerate(('main','challenge')):
        # The sampling unit is a review. A multinomial draw over profiles with
        # probabilities proportional to multiplicity exactly resamples reviews.
        cells={}
        for c in (0,1):
            for h in ([-1] if p==0 else [0,1]):
                cm=np.zeros((DRAWS+1,3,5,3,3),np.int32)
                for label in range(3):
                    ix=(part==p)&(y==label)&(comma==c)
                    if h!=-1:ix&=screen==h
                    w=mass[ix]
                    require(w.sum()==(400 if not p else 60),'Unbalanced cell')
                    enc=np.eye(3,dtype=float)[pred[ix]].reshape(len(w),-1)
                    obs=np.vstack([w,rng.multinomial(int(w.sum()),w/w.sum(),size=DRAWS)])
                    cm[:,:,:,label,:]=(obs@enc).reshape(-1,3,5,3)
                cells[c,h]=cm
        panels=[('all',-1,-1),('no_comma',0,-1),('comma',1,-1)]
        if p:panels+=[('miss',-1,0),('hit',-1,1)]+[(f'comma{c}_hit{h}',c,h) for c in (0,1) for h in (0,1)]
        for label,com,hit in panels:
            key=name+'_'+label
            count=sum(v for (cc,hh),v in cells.items() if com in (-1,cc) and hit in (-1,hh))
            keep=(part==p)
            if com!=-1:keep&=comma==com
            if hit!=-1:keep&=screen==hit
            n=int(mass[keep].sum())
            require(np.all(count.sum((-1,-2))==n),'Wrong denominator')
            ff=f1(count)
            seed=ff.mean(-1)
            avg=seed.mean(1)
            for i,arm in enumerate(ARMS):
                neg,neu,pos=ff[0,:,i].mean(0)
                scores.append(dict(panel=key,arm=arm,n=n,hits=int(mass[keep]@screen[keep]),
                     D_changed=int(mass[keep]@d[keep]),guard_changed=int(mass[keep]@guard[keep]),
                     macro=avg[0,i],accuracy=np.trace(count[0,:,i],axis1=-2,axis2=-1).mean()/n,
                     neg_f1=neg,neu_f1=neu,pos_f1=pos,
                     seed_42=seed[0,0,i],seed_43=seed[0,1,i],seed_44=seed[0,2,i]))
            for pair in PAIRS:
                a,b=[ARMS.index(x) for x in pair.split('-')]
                delta=avg[:,a]-avg[:,b]
                contrasts[key,pair]=delta
                output.append(dict(panel=key,contrast=pair,n=n,**estimate(delta[0],delta[1:])))
        for a,b in ([('comma','no_comma')] if not p else [('comma','no_comma'),('hit','miss')]):
            for pair in PAIRS:
                diff=contrasts[name+'_'+a,pair]-contrasts[name+'_'+b,pair]
                output.append(dict(panel=name+'_'+a+'_minus_'+b,contrast=pair,n=int(mass[part==p].sum()),
                                  **estimate(diff[0],diff[1:])))
    save("public_scores",scores)
    save("public_contrasts",output)
    print("Public score rows",len(scores),"contrast rows",len(output))
if __name__=="__main__":
    operations()
    public()
