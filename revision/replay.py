"""Recalculate group-paired tests and post hoc diagnostics. Needs only NumPy and the count files."""
import os
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
import csv
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from inference import Groups, Score, compare, dense_f1, adjust, estimate, BOOT, DRAWS, require

ROOT=Path(__file__).resolve().parent
LAYOUT=json.loads((ROOT/"layout.json").read_text(encoding="utf8"))
OUT=ROOT/"replicated"
def score(counts,g,accuracy=False):
    # Matrix axes: group, seed, condition, gold, predicted.
    h=counts.astype(float)
    if accuracy:
        features=np.stack([np.trace(h,axis1=-2,axis2=-1),h.sum((-2,-1))],axis=-1)[...,None,:]
    else:
        features=np.stack([2*h.diagonal(axis1=-2,axis2=-1),h.sum(-1)+h.sum(-2)],-1)
    shape=features.shape[1:]
    mat=features.reshape(len(features),-1)
    f=dense_f1(mat.sum(0),shape)[0]
    draws=np.empty((g.draws,h.shape[2]))
    for start in range(0,g.draws,500):
        draws[start:start+500]=dense_f1(g.weights[start:start+500]@mat,shape).mean(axis=(1,3))
    return Score(mat,shape,f.mean(-1),draws,f.mean(0))

def contrast(a,b,w):
    return estimate((a.mean-b.mean)@w,(a.draws-b.draws)@w)

def resample(n,swaps=False):
    return Groups(np.arange(n),swaps=swaps)

def paired(m,data,out):
    policies=LAYOUT["policies"][m]
    new=[]
    for name,panel in (("external","external"),("test","internal")):
        cm=data[panel]
        g=resample(len(cm),True)
        g.n=int(cm[:,0,0,0].sum())
        assert (cm.sum((-2,-1))==cm[:,0:1,0:1,0:1].sum((-2,-1))).all()
        s={a:score(cm[:,:,i],g) for i,a in enumerate(policies)}
        w=np.r_[0.,np.ones(cm.shape[3]-1)/(cm.shape[3]-1)]
        net=w.copy()
        net[0]=-1.
        fam=[]
        for pair in ("C-B","B-A","E-A","D-A","guard-D","G-guard"):
            x,y=pair.split("-")
            if x not in s: continue
            fam.append(dict(split=name,model=m,contrast=pair,**compare(g,s[x],s[y],w)))
        adjust(fam)
        out['confirm'].extend(fam)
        for pair,weights in ([("C-A",w),("C-E",w)] if panel=="external" else [("C-E",w),("B-A",net)]):
            x,y=pair.split("-")
            new.append(dict(model=m,split=name,contrast=pair,measure="net" if weights is net else "score",
                            **compare(g,s[x],s[y],weights)))
        if panel=="external":
            out["version"].append(dict(model=m,**compare(g,s['C'],s['B'],net)))
            for a in policies:
                out["external_scores"].append(dict(model=m,arm=a,proposal=s[a].mean[0],raw=s[a].mean[1],
                    **{f"seed_{42+i}":v for i,v in enumerate(s[a].seeds[:,1])}))
            lab=cm[:,0,0,0].sum(-1)
            assert (lab.sum(1)==1).all() and (lab.sum(0)==255).all()
            rand=np.random.default_rng(BOOT)
            g.weights.fill(0)
            for cls in range(3):
                ids=data["stratum_order"][cls]
                assert np.array_equal(np.sort(ids),np.flatnonzero(lab[:,cls]))
                draw=rand.choice(ids,(DRAWS,len(ids)))
                np.add.at(g.weights,(np.arange(DRAWS)[:,None],draw),1.)
                assert np.all(g.weights[:,ids].sum(1)==255)
            t={a:score(cm[:,:,policies.index(a)],g) for a in "ABCE"}
            for pair in ("C-B","C-A","C-E"):
                x,y=pair.split("-")
                out["stratified"].append(dict(model=m,contrast=pair,**contrast(t[x],t[y],w)))
        else:
            both=data['changed']
            orig=data["changed_baseline"]
            assert both.sum(axis=(-2,-1))[:,0,0].sum()==12996
            modified=np.array(cm)
            for i,k in enumerate(LAYOUT["insertions"]):
                modified[:,:,:,LAYOUT["conditions"].index(k)]=data["replacement"][:,:,:,i]
            assert np.array_equal(cm.sum(-1),modified.sum(-1))
            u={a:score(modified[:,:,i],g) for i,a in enumerate(policies)}
            for pair in ("B-A","C-B","D-A","guard-D"):
                x,y=pair.split("-")
                for subset,wt in [("insert",np.r_[np.zeros(7),np.ones(3)/3,np.zeros(3)]),("grid",w)]:
                    out["collision"].append(dict(model=m,contrast=pair,scope=subset,
                         original=(s[x].mean-s[y].mean)@wt,**contrast(u[x],u[y],wt)))
            rr={a:score(both[:,:,policies.index(a)],g) for a in "AB"}
            bb={a:score(orig[:,:,policies.index(a)],g) for a in "AB"}
            for j,kind in enumerate(["ascii","delete","insert","repeat","grid"]):
                idx=list(range(12)) if j==4 else list(range(j*3,j*3+3))
                for pop in ("all","changed"):
                    if pop=="all":
                        ids=[x+1 for x in idx]
                        a,b=s["A"],s["B"]
                        base=lambda t:(s[t].mean[0],s[t].draws[:,0])
                        n=g.n*len(idx)
                    else:
                        ids=idx
                        a,b=rr["A"],rr["B"]
                        base=lambda t:(bb[t].mean[ids].mean(),bb[t].draws[:,ids].mean(1))
                        n=int(both[:,0,0,idx].sum())
                    a0,boot0=base("A")
                    b0,boot1=base("B")
                    x=a.mean[ids].mean()
                    y=b.mean[ids].mean()
                    dr=(b.draws[:,ids]-a.draws[:,ids]).mean(1)
                    out["exposure"].append(dict(model=m,kind=kind,subset=pop,condition_rows=n,A0=a0,A=x,B0=b0,B=y,
                           **estimate(y-x,dr),**estimate((y-x)-(b0-a0),dr-boot1+boot0,"net_")))
        del g,s
    adjust(new)
    out["posthoc"].extend(new)

def reviewed(m,data,out):
    policies=LAYOUT["policies"][m]
    for role in ("main","diagnostic"):
        g=resample(len(data[role+'_source']))
        for ref in ("source","consensus"):
            h=data[role+"_"+ref]
            totals=h[:,0,0,0].sum((0,2))
            for metric in (["accuracy","macro_f1"] if (totals>0).all() else ["accuracy"]):
                s={a:score(h[:,:,i],g,metric=="accuracy") for i,a in enumerate(policies)}
                for pair in ("C-B","C-A","D-A","guard-A","guard-D"):
                    x,y=pair.split('-')
                    out["reviewed"].append(dict(model=m,role=role,reference=ref,metric=metric,n=len(h),
                        **dict(zip(LAYOUT["classes"],totals)),
                        **{a:s[a].mean[0] for a in ("A","B","C","E","D","guard")},contrast=pair,
                        **contrast(s[x],s[y],np.ones(1))))

def repair(m,data,out):
    require(["B","C"] in LAYOUT["pairs"],"Missing matched B to C counts. Rebuild with revision.reduce.")
    j=data["joint"].astype(float)
    t=data["transitions"].astype(float)
    g=resample(len(j))
    size=j[:,0,0].sum(-1)
    assert size.sum()==1447 and len(j)==818
    denom=g.weights@size
    def gap(d,n=1):
        v=d.mean(1)/n
        return estimate(v.sum()/size.sum(),(g.weights@v)/denom)
    for z,(src,dst) in enumerate(LAYOUT["pairs"]):
        u=j[:,:,z,:]
        assert (u.sum(-1)==size[:,None]).all()
        out["joint_pairs"].append(dict(model=m,contrast=dst+"-"+src,**dict(zip(LAYOUT["joint_bins"],u.sum((0,1)).astype(int))),
                                        **gap(u[:,:,3]-u[:,:,2])))
        if (src,dst)==("B","C"):
            result=out["joint_pairs"][-1]
            net=(result["gained"]-result["lost"])/(size.sum()*len(LAYOUT["seeds"]))
            require(abs(net-result["delta"])<1.e-12,"B to C denominator mismatch")
            print(f"{m} C-B joint: {result['gained']} gained, {result['lost']} lost, "
                  f"{100*net:+.2f} [{100*result['low']:+.2f}, {100*result['high']:+.2f}] pp")
        for label,idx in [("original",[0]),("variants",[1,2,3,4])]+[(k,[i]) for i,k in enumerate(LAYOUT["matched"]) if i]:
            v=t[:,:,z][:,:,idx].sum(2)
            assert (v.sum(-1)==len(idx)*size[:,None]).all()
            out["decisions"].append(dict(model=m,contrast=dst+"-"+src,scope=label,
                **dict(zip(LAYOUT["transition_types"],v.sum((0,1)).astype(int))),
                **gap(v[:,:,3]-v[:,:,2],len(idx))))
    for k,ix in [('original',[0]),('variants',[1,2,3,4])]:
        v=data["guard"][:,:,ix].sum((0,1,2))
        out["selectivity"].append(dict(model=m,scope=k,**dict(zip(LAYOUT["guard_bins"],v))))

def main():
    OUT.mkdir(exist_ok=True)
    rows=defaultdict(list)
    for m in LAYOUT["policies"]:
        print("Resampling",m,flush=True)
        with np.load(ROOT/(m+".npz"),allow_pickle=False) as data:
            paired(m,data,rows)
            reviewed(m,data,rows)
            repair(m,data,rows)
    for row in rows["posthoc"]:
        row["holm_within_model"]=row.pop("p_holm")
    adjust(rows["posthoc"])
    with np.load(ROOT/"shared.npz",allow_pickle=False) as shared:
        group=resample(300,True)
        left=score(shared["berturk"],group)
        for name in shared.files:
            if name=="berturk":continue
            rows["shared"].append(dict(contrast=name+"-berturk",**compare(group,score(shared[name],group),left,np.full(12,1/12))))
        adjust(rows["shared"])
    for key,records in rows.items():
        with (OUT/(key+".csv")).open("w",encoding="utf8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]))
            w.writeheader()
            w.writerows(records)
    archived=ROOT/"contrasts.csv"
    if archived.exists():
        old={(r["split"],r["model"],r["contrast"]):r for r in csv.DictReader(archived.open(encoding="utf-8-sig"))}
        assert len(rows["confirm"])==len(old)==46
        for r in rows["confirm"]:
            o=old[r["split"],r["model"],r["contrast"]]
            for k in ["delta","low","high","p","p_holm","seed_42","seed_43","seed_44"]:
                require(abs(float(o[k])-r[k])<1.e-10,str((r["model"],k,r[k],o[k])))
        print("All 46 archived tests, intervals, adjusted p values and seed differences reproduced.")
    targets={r["contrast"]:r for r in csv.DictReader((ROOT/"shared_tests.csv").open(encoding="utf-8-sig"))}
    for row in rows["shared"]:
        for k in ["delta","low","high","p","p_holm"]:
            require(abs(float(targets[row["contrast"]][k])-row[k])<1.e-10,str((row["contrast"],k,row[k])))
    print("Eight shared comparisons reproduced.")
if __name__=="__main__":main()
