"""Re-estimate the registered contrasts and add descriptive paired uncertainty."""
import numpy as np
from phase5.inference import Groups, adjust, compare, dense_f1, estimate, intervals, transition
from phase5.study import (BASE, MAIN, PANELS, GRID, FAMILIES, LABELS, SEEDS, SHARED,
                          table, indexed, labels, require, check_num, read, read_rows,
                          panel_name, arms, MODELS, write)


def composition(y):
    return dict(zip(LABELS, map(int,np.bincount(y,minlength=3))))


def confirm(row, reference):
    for k in ("delta","low","high","se","p","groups","draws","p_holm"):
        if k in reference:
            check_num(row[k],float(reference[k]),k)


def primary_panel(split, model, refs, data, masks, groups, out):
    external = split=="external"
    y,g = labels(refs[MAIN if external else "original"])
    root = BASE/split
    targets = indexed(table(root/"tests.csv"),"model","contrast")
    scores = {}
    checks = indexed(table(root/"seeds.csv"),"model","arm","panel","seed")
    cells = indexed(table(root/"conditions.csv"),"model","arm","panel")
    for arm, values in data.items():
        pred = values[MAIN] if external else np.stack([values[k][:,:,1] for k in PANELS],axis=2)
        score = groups.score(y,pred)
        scores[arm] = score
        for j,k in ([(1,MAIN)] if external else enumerate(PANELS)):
            for h,seed in enumerate(SEEDS):
                sr = checks[model,arm,k,str(seed)]
                check_num(score.seeds[h,j],float(sr["f1"]),k)
                if external:
                    check_num(score.seeds[h,0],float(sr["base_f1"]),"corrected")
            row = cells[model,arm,k]
            for label,v in zip(LABELS,score.classes[j],strict=True):
                check_num(v,float(row[label]),label)
        out["performance"].append(summarize(split,model,arm,score,groups,y,pred))
        if not external and arm=="A":
            grid_effects(model,y,g,pred,score,groups,masks,cells,out)
    family = []
    for contrast in FAMILIES:
        a,b = contrast.split("-")
        if a not in scores:
            continue
        left, right = scores[a],scores[b]
        weights = [0.,1.] if external else [0.]+[1/12]*12
        paired = compare(groups,left,right,weights)
        kind = ("primary" if external and model=="berturk" and contrast=="C-B"
                else "controlled" if not external and contrast=="B-A" else "secondary")
        family.append(dict(split=split,model=model,contrast=contrast,role=kind,
                           left=left.mean @ weights,right=right.mean @ weights,**paired))
        # Descriptive change from the matched baseline, never used for model selection.
        diff = left.mean-right.mean
        boot = left.draws-right.draws
        out["paired_baseline"].append(dict(split=split,model=model,contrast=contrast,
            baseline="corrected" if external else "clean",n=groups.n, groups=groups.g,
            **estimate(diff[0],boot[:,0],"base_"),
            **estimate(diff[1:].mean()-diff[0],boot[:,1:].mean(1)-boot[:,0],"net_")))
    require(len(family)==len(arms(model))-1,"Ablation family size")
    adjust(family)
    for r in family:
        confirm(r,targets[model,r["contrast"]])
        p = r["p"] if r["role"]=="primary" else r["p_holm"]
        r["decision"] = ("positive" if r["delta"]>0 else "negative") if p<=.05 else "inconclusive"
        r["family_size"] = len(family)
    out["contrasts"].extend(family)
    if external:
        r = compare(groups,scores["C"],scores["B"],[-1.,1.])
        confirm(r,indexed(table(root/"adjusted.csv"),"model")[(model,)])
        out["adjusted"].append(dict(model=model,contrast="(C-B)raw-(C-B)corrected",**r))
        explain_external(model,groups,scores,y,out)
    else:
        # No averaging of confusion matrices across seeds.
        for a in arms(model):
            score = scores[a]
            gr = indexed(table(root/"grid.csv"),"model","arm")[model,a]
            check_num(score.mean[1:].mean(),float(gr["grid_f1"]),"grid")
            check_num(score.seeds[:,1:].mean(1).std(ddof=1),float(gr["grid_sd"]),"grid sd")
            if a in "ABCE":
                require(int(gr["common_n"])==groups.n,"Truncation coverage")
                check_num(gr["common_noisy"],score.mean[1:].mean(),"untruncated")
                check_num(gr["common_clean"],score.mean[0],"untruncated base")


def explain_external(model,groups,scores,y,out):
    """Post-test diagnostics on the registered contrast. No extra hypothesis tests."""
    b,c = scores["B"],scores["C"]
    def raw(s, mat):
        return dense_f1(mat,s.shape)[:,:,1,:].mean(1)
    def leave_one(s):
        return raw(s,s.mat.sum(0)-s.mat).mean(1)
    by_class = c.classes[1]-b.classes[1]
    samples = raw(c,groups.weights @ c.mat)-raw(b,groups.weights @ b.mat)
    for j,label in enumerate(LABELS):
        out["class_effects"].append(dict(model=model,label=label,n=int((y==j).sum()),
            B=b.classes[1,j],C=c.classes[1,j],**estimate(by_class[j],samples[:,j])))
    full = by_class.mean()
    omitted = leave_one(c)-leave_one(b)
    out["influence"].append(dict(model=model,groups=groups.g,delta=full,loo_min=omitted.min(),
        loo_max=omitted.max(),max_abs_shift=np.max(np.abs(omitted-full)),
        sign_reversals=int(np.count_nonzero(full*omitted<0))))


def summarize(split, model, arm, score, groups, y, pred):
    avg = score.seeds[:,1:].mean(1)
    nboot = score.draws[:,1:].mean(1)
    base = score.seeds[:,0]
    before = np.broadcast_to(pred[:,:,:1],pred[:,:,1:].shape)
    t = transition(y,before,pred[:,:,1:])
    point = t.mean(0)
    lo,hi = intervals(groups.means(t))
    record = dict(split=split,model=model,arm=arm,n=groups.n,groups=groups.g,
                  baseline="corrected" if split=="external" else "clean",
                  base=base.mean(),base_sd=base.std(ddof=1) if len(base)>1 else None,
                  score=avg.mean(),score_sd=avg.std(ddof=1) if len(avg)>1 else None,
                  score_low=intervals(nboot)[0],score_high=intervals(nboot)[1],
                  **estimate((base-avg).mean(),score.draws[:,0]-nboot,"loss_"))
    for i,kind in enumerate(("flip","harmed","helped","wrong_to_wrong")):
        record.update({kind:point[i],kind+"_low":lo[i],kind+"_high":hi[i]})
    for i,label in enumerate(LABELS):
        record[label+"_base_f1"] = score.classes[0,i]
        record[label+"_f1"] = score.classes[1:,i].mean()
    for h,seed in enumerate(SEEDS):
        record[f"seed_{seed}"] = avg[h] if len(avg)>1 else None
    return record


def grid_effects(model,y,g,pred,score,groups,masks,cells,out):
    # Changed-only estimates condition on the actual text difference, not on prediction changes.
    keep = np.column_stack([masks[k] for k in GRID])
    baseline = np.broadcast_to(pred[:,:,:1],pred[:,:,1:].shape)
    altered = groups.score(y,np.concatenate((baseline,pred[:,:,1:]),axis=2),
                           np.concatenate((keep,keep),axis=1))
    total = len(GRID)
    for i,k in enumerate(GRID):
        for restricted in (False,True):
            mask = keep[:,i] if restricted else np.ones(len(y),dtype=bool)
            ref = cells[model,"A",k.replace("grid","changed") if restricted else k]
            a,b = (i,i+total) if restricted else (0,i+1)
            s = altered if restricted else score
            require(int(ref["n"])==mask.sum() and int(ref["groups"])==len(set(g[mask])),"Grid count")
            check_num(ref["f1"],s.mean[b],"restricted mean")
            check_num(ref["base_f1"],s.mean[a],"restricted baseline")
            point = s.mean[a]-s.mean[b]
            samples = s.draws[:,a]-s.draws[:,b]
            kind,rate = k.split("/")[1].split("-")
            out["noise"].append(dict(model=model,kind=kind,rate=int(rate),subset="changed" if restricted else "all",
               n=int(mask.sum()),groups=len(set(g[mask])),**composition(y[mask]),
               changed=int(keep[:,i].sum()),base=s.mean[a],score=s.mean[b],
               **estimate(point,samples,"loss_"),flips=float(ref["flips"]),accuracy=float(ref["accuracy"]),
               **{label+"_f1":s.classes[b,j] for j,label in enumerate(LABELS)}))


def shared(out):
    raw = read_rows(SHARED/"test.jsonl")
    by_id = {(r["row_id"],panel_name(r)):r for r in raw}
    originals = [r for r in raw if panel_name(r)=="original"]
    require(len(originals)==300 and len(raw)==len(by_id)==3900,"Shared shape")
    y = np.array([LABELS.index(r["label"]) for r in originals])
    groups = Groups([r["group_id"] for r in originals])
    require(groups.g==300 and composition(y)==dict.fromkeys(LABELS,100),"Shared groups")
    order = [[by_id[r["row_id"],k]["example_id"] for k in PANELS] for r in originals]
    rows = indexed(table(SHARED/"comparison.csv"),"system")
    for system in (*MODELS, "llama","bilge-gguf","deepseek","gpt-oss","jev"):
        names = [f"{system}-{s}" for s in SEEDS] if system in MODELS else [system.removesuffix("-gguf")]
        values = []
        for name in names:
            f = SHARED/"predictions"/(name+".jsonl")
            require(read(f.with_suffix(".meta.json"))["system"]==system,"Model mismatch")
            lookup = {r["example_id"]:((*LABELS,"invalid").index(r["prediction"])) for r in read_rows(f)}
            values.append(np.array([[lookup[key] for key in family] for family in order]))
        pred = np.stack(values,axis=1)
        s = groups.score(y,pred)
        row = summarize("shared",system,"A" if system in MODELS else "fixed",s,groups,y,pred)
        ref = rows[(system,)]
        check_num(ref["clean"],row["base"],"shared original")
        check_num(ref["noisy"],row["score"],"shared noisy")
        out["performance"].append(row)
    tests = table(SHARED/"shared_tests.csv")
    family = [dict(contrast=r["contrast"],p=float(r["p"])) for r in tests]
    adjust(family)
    for r,original in zip(family,tests,strict=True):
        check_num(original["p_holm"],r["p_holm"],"shared family")
    out["shared_tests"] = tests
