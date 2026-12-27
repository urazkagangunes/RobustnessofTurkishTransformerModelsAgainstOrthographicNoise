"""Verify the morphological and joint analyses, with paired intervals for flip and harm rates."""
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from scripts.phase2_analysis import probe_features
from phase5.study import (WORK, BASE, MATCHED, KINDS, SEEDS, require, check_num, indexed,
                          labels, table)
from phase5.effects import composition
from phase5.inference import Groups, intervals, estimate, transition


def features(probes, out):
    expected = {k:[] for k in MATCHED}
    for r, variants in probes:
        for kind in KINDS:
            expected["matched/"+kind].append((r["row_id"],r["group_id"],r["label"],r["text"],variants[kind]))
    packages = Path.home()/"PycharmProjects/TurkishSentimentComparison/.venv/Lib/site-packages"
    # Only the frozen tokenizer files and morphological analyses are used. No model inference.
    with TemporaryDirectory() as tmp, chdir(WORK):
        feat = probe_features(expected, packages, Path(tmp))
        repair = table(Path(tmp)/"restoration.csv")
    require(repair==table(BASE/"test/restoration.csv"), "Repair rates changed")
    out["restoration"] = repair
    return feat


def crosscheck(row, point, samples):
    check_num(row["delta"],point,"probe estimate")
    for k,x in zip(("ci_low","ci_high"),intervals(samples),strict=True):
        check_num(row[k],x,k)


def morphology(model, refs, data, out):
    old = indexed(table(BASE/"test/regions.csv"),"model","arm","panel","contrast")
    for panel, contrasts in (("morph",["root-suffix"]),("negated",["negation-root","negation-suffix"])):
        ref = refs[panel+"/root"]
        y,g = labels(ref)
        group = Groups(g)
        for contrast in contrasts:
            ka,kb = [panel+"/"+region for region in contrast.split("-")]
            require(refs[ka]==ref==refs[kb],"Different probe families")
            for arm,v in data.items():
                a,b = [transition(y,v[k][:,:,0],v[k][:,:,1]) for k in (ka,kb)]
                diff = a-b
                samples = group.means(diff)
                crosscheck(old[model,arm,panel,contrast],diff[:,0].mean(),samples[:,0])
                out["regions"].append(dict(model=model,arm=arm,subset=panel,contrast=contrast,
                    n=len(y),groups=group.g,**composition(y),first_flip=a[:,0].mean(),second_flip=b[:,0].mean(),
                    **estimate(diff[:,0].mean(),samples[:,0],"flip_"),
                    **estimate(diff[:,1].mean(),samples[:,1],"harm_")))


def joint(model, refs, data, out):
    ref = refs[MATCHED[0]]
    require(all(refs[k]==ref for k in MATCHED), "Unpaired matched probes")
    y,g = labels(ref)
    group = Groups(g)
    original = indexed(table(BASE/"test/joint.csv"),"model","arm","seed")
    diffs = indexed(table(BASE/"test/joint_differences.csv"),"model","contrast")
    for arm,v in data.items():
        pred = np.stack([v[MATCHED[0]][:,:,0]]+[v[k][:,:,1] for k in MATCHED],axis=-1)
        hit = pred==y[:,None,None]
        stable = hit.all(2)
        any_flip = (pred!=pred[:,:,:1]).any(2)
        loss = hit[:,:,0] & ~stable
        for i,s in enumerate(SEEDS):
            prev = original[model,arm,str(s)]
            check_num(prev["all_correct"],stable[:,i].mean(),"stable")
            check_num(prev["any_flip"],any_flip[:,i].mean(),"any flip")
            check_num(prev["loss_given_correct"],loss[:,i].sum()/hit[:,i,0].sum(),"loss")
        source = stable.mean(1)
        if arm=="A":
            base = source
        samples = group.means(np.stack((source,source-base),axis=1))
        if arm!="A":
            crosscheck(diffs[model,arm+"-A"],(source-base).mean(),samples[:,1])
        out["joint"].append(dict(model=model,arm=arm,n=len(y),groups=group.g,**composition(y),
            clean_accuracy=hit[:,:,0].mean(),any_flip=any_flip.mean(),
            loss_given_correct=(loss.sum(0)/hit[:,:,0].sum(0)).mean(),all_correct=source.mean(),
            low=intervals(samples[:,0])[0],high=intervals(samples[:,0])[1],
            **estimate((source-base).mean(),samples[:,1],"vs_A_")))


def language_groups(model, refs, v, f, out):
    """Group bootstrap of ratios of counts, conditional on nonempty cells."""
    known = f["known"]
    y,g = labels(refs[MATCHED[0]])
    group = Groups(g)
    old = indexed(table(BASE/"test/subgroups.csv"),"model","arm","seed","kind","category")
    records, columns = [],[]
    for j,kind in enumerate(KINDS,1):
        before,after = v["matched/"+kind].transpose(2,0,1)
        change = before!=after
        correct = before==y[:,None]
        masks = {"recognized":known[:,0]&known[:,j],"unrecognized":known[:,0]&~known[:,j],
                 "unknown_original":~known[:,0]}
        if model!="char-svm":
            length = f[model][:,j]-f[model][:,0]
            visible = f["unclipped"] & ~f[model+"_invisible"][:,j-1]
            masks.update(longer=visible&(length>0),same=visible&(length==0),shorter=visible&(length<0),
                         invisible=f["unclipped"]&~visible,clipped=~f["unclipped"])
            require(np.all(np.sum(list(masks.values())[3:],axis=0)==1),"Token partitions")
        for category,keep in masks.items():
            if not keep.any():
                continue
            if category not in ("clipped","invisible"):
                for h,s in enumerate(SEEDS):
                    r = old[model,"A",str(s),kind,category]
                    for key,number in (("n",keep.sum()),("flips",change[keep,h].sum()),
                                       ("original_correct",correct[keep,h].sum()),
                                       ("harmed",(change[keep,h]&correct[keep,h]).sum())):
                        require(int(r[key])==number,"Different subgroup "+category)
            harmed = change & correct
            records.append(dict(model=model,arm="A",kind=kind,category=category,n=int(keep.sum()),
                           groups=len(set(g[keep])),**composition(y[keep]),flip=change[keep].mean(),
                           harm= harmed[keep].mean(),correct_sources_seed_total=int(correct[keep].sum()),
                           harm_given_correct=harmed[keep].sum()/correct[keep].sum() if correct[keep].any() else None))
            columns.extend((keep,keep*change.mean(1),keep*harmed.mean(1)))
    sums = group.weights @ group.grouped(np.column_stack(columns))
    for j,row in enumerate(records):
        size = sums[:,j*3]
        for offset,stat in ((1,"flip"),(2,"harm")):
            lo,hi = intervals(sums[:,j*3+offset]/size) if size.min()>0 else (None,None)
            row[stat+"_low"],row[stat+"_high"] = lo,hi
        out["subgroups"].append(row)
