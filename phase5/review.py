"""Human review sensitivity. Keep both text versions and both reviewers in each draw."""
import numpy as np
from phase5.effects import composition
from phase5.inference import Groups, intervals, estimate
from phase5.study import (LABELS, ROOT, WORK, MAIN, DIAG, BASE, BOOT, DRAWS, table,
                          check_num, indexed, labels, read_rows, require)


def kappa(matrices):
    n = matrices.sum(axis=(-1,-2))
    observed = np.trace(matrices,axis1=-2,axis2=-1)/n
    expected = (matrices.sum(-1)*matrices.sum(-2)).sum(-1)/n**2
    require((expected<1).all(),"Undefined kappa in the sentiment sample")
    return observed,(observed-expected)/(1-expected)


def reviewer_intervals(decisions, archived, out):
    categories = (*LABELS,"uncertain")
    rng = np.random.default_rng(BOOT)
    by_role = {}
    for role in ("main","diagnostic"):
        review = [d for d in decisions if d["role"]==role]
        n = len(review)
        counts = np.zeros((n,4,4))
        for j,d in enumerate(review):
            for a,b in zip(*d["decisions"],strict=True):
                counts[j,categories.index(a),categories.index(b)]+=1
        require((counts.sum((1,2))==2).all(),"Missing text version")
        # The pooled estimate keeps the observed 120:55 sampling design fixed.
        picks = rng.integers(n,size=(DRAWS,n))
        weights = np.zeros((DRAWS,n))
        np.add.at(weights,(np.arange(DRAWS)[:,None],picks),1)
        boot = (weights @ counts.reshape(n,-1)).reshape(DRAWS,4,4)
        accept = np.array([int(r["eligible"]) for r in review])
        by_role[role] = (counts.sum(0),boot,accept.sum(),weights @ accept)
    by_role["pooled"] = tuple(a+b for a,b in zip(*by_role.values(),strict=True))
    for role,(mat,boot,valid,draws) in by_role.items():
        n = int(mat.sum()/2)
        ref = archived if role=="pooled" else archived[role]["sentiment"]
        p,k = kappa(mat)
        check_num(p,ref["agreement"],"sentiment agreement")
        check_num(k,ref["kappa"],"sentiment kappa")
        p_boot,k_boot = kappa(boot)
        row = dict(role=role,pairs=n,decisions=2*n,matched=int(np.trace(mat)),eligible=int(valid))
        for key,point,samples in (("agreement",p,p_boot),("kappa",k,k_boot),("eligibility",valid/n,draws/n)):
            row[key]=point
            row[key+"_low"],row[key+"_high"]=intervals(samples)
        out["agreement"].append(row)


def sensitivity(model, decisions, refs, data, out):
    reviewed = {(r["role"],r["row_id"]):r for r in decisions if r["eligible"]}
    old = indexed(table(BASE/"external/review.csv"),"model","arm","panel","kind","reference")
    for role,panel in (("main",MAIN),("diagnostic",DIAG)):
        raw = read_rows(WORK/ROOT/(role+".jsonl"))
        kind_list = ["all"] if role=="main" else ["all","delete","insert","repeat"]
        for kind in kind_list:
            ids = [i for i,r in enumerate(raw) if (role,r["row_id"]) in reviewed
                   and (kind=="all" or kind==r["kind"])]
            human = np.array([LABELS.index(reviewed[role,raw[i]["row_id"]]["consensus"]) for i in ids])
            y,g = labels(refs[panel])
            group = Groups(g[ids])
            require(group.g==len(ids),"Review group repeated")
            if model=="berturk" and kind=="all":
                for a,u in enumerate(LABELS):
                    for b,v in enumerate(LABELS):
                        out["label_transitions"].append(dict(role=role,source=u,human=v,
                            n=int(((y[ids]==a)&(human==b)).sum())))
            estimates = {}
            # Accuracy is defined for both references, even when a class is absent.
            for name,truth in (("source",y[ids]),("human",human)):
                valid_macro = len(set(truth))==3
                summary = dict(model=model,role=role,kind=kind,reference=name,n=len(ids),
                               groups=group.g,**composition(truth))
                stats = {}
                for arm,v in data.items():
                    ref = old[model,arm,panel,kind,name]
                    pred = v[panel][ids]
                    accuracy = (truth[:,None]==pred[:,:,1]).mean(1)
                    check_num(ref["accuracy"],accuracy.mean(),"review accuracy")
                    require(int(ref["eligible"])==len(ids),"Missing pair")
                    f1 = None
                    if valid_macro:
                        f1 = group.score(truth,pred)
                        check_num(ref["raw_f1"],f1.mean[1],"review raw F1")
                        check_num(ref["corrected_f1"],f1.mean[0],"review corrected F1")
                    else:
                        require(not ref["raw_f1"] and not ref["corrected_f1"],"Absent reference class")
                    if arm in ("B","C"):
                        stats[arm]=(accuracy,f1)
                for metric in ("accuracy","macro_f1"):
                    if metric=="macro_f1" and not valid_macro:
                        continue
                    b,c = stats["B"],stats["C"]
                    if metric=="accuracy":
                        before,after = b[0].mean(),c[0].mean()
                        draws = group.means(c[0]-b[0])[:,0]
                    else:
                        before,after = b[1].mean[1],c[1].mean[1]
                        draws = c[1].draws[:,1]-b[1].draws[:,1]
                    estimates[name,metric] = (after-before,draws)
                    out["review"].append(dict(**summary,metric=metric,B=before,C=after,
                                              **estimate(after-before,draws)))
            for metric in ("accuracy","macro_f1"):
                if ("human",metric) not in estimates:
                    continue
                a,x=estimates["human",metric]
                b,z=estimates["source",metric]
                out["reference_difference"].append(dict(model=model,role=role,kind=kind,n=len(ids),
                    metric=metric,**estimate(a-b,x-z)))
