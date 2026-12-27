"""Independently reconcile data, experiment arms, hashes and optional completed runs."""
import argparse
from collections import Counter
import json
from pathlib import Path

from robustness.common import ENCODERS, LABELS, read_rows, sha256, verify_files, write_json
from robustness.leakage import check_training, fingerprint, matches
from robustness.noise import ASCII, KINDS
from robustness.data import normalized, WORD_THRESHOLD
from robustness.transfer import check_bundle, paired_training
from scripts.run_transfer import verify_run
from scripts.score_transfer import ARM, panels


def require(value, message):
    if not value:
        raise ValueError(message)


def edit_ok(x,y,op,i):
    if x[:i] != y[:i]:
        return False
    if op=="ascii":
        return x[i]!=y[i] and y[i]==x[i].translate(ASCII) and y[i+1:]==x[i+1:]
    if op=="delete":
        return y[i:]==x[i+1:]
    if op in ("repeat","insert"):
        return y[i+1:]==x[i:] and (y[i]==x[i])==(op=="repeat")
    return False


def audit_data(data,bundle):
    m=verify_files(data)
    meta=check_bundle(data,bundle)
    train=read_rows(data/"train.jsonl")
    val=read_rows(data/"validation_clean.jsonl")
    val_ids={r["row_id"]:r["text"] for r in val}
    safe=set(read_rows(data/"reserved.jsonl"))
    external=read_rows(bundle/"external.jsonl")
    dev=read_rows(bundle/"dev.jsonl")
    ext_texts=[r[k] for r in external for k in ("text","corrected")]
    dev_texts=[r[k] for r in dev for k in ("text","corrected")]
    base_texts=[r["text"] for r in train+val+read_rows(data/"test_clean.jsonl")]
    history=[normalized(s) for s in base_texts]
    held=[normalized(s) for s in ext_texts]
    sources=[normalized(s) for s in dev_texts]
    require(len({r["row_id"] for r in external})==len(external),"Duplicate external group")
    require(all(fingerprint(r["text"])==r["row_id"] and r["text"]!=r["corrected"] for r in external),
            "Invalid external text")
    require(not (set(held)&set(sources+history)) and not set(sources)&set(history),"Exact overlap")
    check_training(ext_texts+dev_texts,safe)
    overlaps={}
    for width,limit in ((4,m["near_threshold"]),(3,m["near_threshold"]),(0,WORD_THRESHOLD)):
        hits=matches(history,held+sources,width,limit)+matches(sources,held,width,limit)
        require(not hits,"External near overlap")
        overlaps[str(width)]=hits
    safe.update(map(fingerprint,ext_texts))
    for name in ("matched","morph"):
        examples=read_rows(bundle/(name+".jsonl"))
        require(len({r["row_id"] for r in examples})==len(examples)==meta[name],"Probe size mismatch")
        for r in examples:
            probes=r["probes"]
            x=val_ids[r["row_id"]]
            safe.update(map(fingerprint,probes.values()))
            if name=="matched":
                loci=[i for i,(c,d) in enumerate(zip(x,probes["ascii"])) if c!=d]
                require(len(loci)==1 and set(probes)==set(KINDS),"Invalid common position")
                for op,t in probes.items():
                    require(edit_ok(x,t,op,loci[0]),"Unequal matched probe budget")
            else:
                require({"root","suffix"}<=set(probes),"Unpaired morphology")
                for region,t in probes.items():
                    require(edit_ok(x,t,"repeat",r["positions"][region]),"Invalid morphology operation")
    after={}
    for seed in (42,43,44):
        edited={}
        for arm in ("random","empirical","noascii"):
            rows=read_rows(bundle/f"{arm}-{seed}.jsonl")
            check_training((r["text"] for r in rows),safe)
            selected={}
            for r,s in zip(train,rows,strict=True):
                rid=r["row_id"]
                require(rid==s["row_id"],"Mismatched arm")
                if s["offset"] is None:
                    require(s["text"]==r["text"] and s["kind"]=="clean","Modified control")
                    continue
                pos=s["offset"]
                require(edit_ok(r["text"],s["text"],s["kind"],pos),"Incorrect edit")
                require(arm!="noascii" or s["kind"]!="ascii","Failed holdout")
                require((s["kind"],s["text"],pos)==paired_training(r,seed,meta["dev_events"])[arm],
                        "Not reproducible")
                selected[rid]=pos
            edited[arm]=selected
        require(edited["random"]==edited["empirical"]==edited["noascii"],"Unmatched training support")
        after[seed]=len(edited["random"])
    return dict(base_hash=sha256(data/"manifest.json"),bundle=sha256(bundle/"manifest.json"),
                source_near_matches=overlaps,external_distribution=Counter(r["label"] for r in external),
                only_ascii=sum(r["text"].translate(ASCII)==r["corrected"].translate(ASCII) for r in external),
                aligned_edits=after,eligible_morph=meta["morph"],eligible_negation=meta["negatives"])


def audit_predictions(data,bundle,out):
    expected={k:[(r,g,y) for r,g,y,_,_ in rows] for k,rows in panels(data,bundle).items()
              if not k.startswith("changed/")}
    bundle_meta = check_bundle(data, bundle)
    # Several inference variants use the same clean checkpoint. Read each weight file once.
    verified = {}
    done=[]
    for path in sorted((out/"scores").glob("*/*.meta.json")):
        info=json.loads(path.read_text(encoding="utf-8"))
        enc,arm,seed,regime=(info[k] for k in ("encoder","arm","seed","regime"))
        require(info["bundle"]==sha256(bundle/"manifest.json") and info["split"]=="validation",
                "Different data or split")
        require(path.parent.name==f"{enc}-{seed}" and path.name==f"{arm}.meta.json",
                "Incorrect prediction filename")
        require(arm==ARM[regime] or regime=="clean" and arm in ("D","guard","G"),"Wrong intervention")
        if enc!="char-svm":
            model=out/f"{enc}-{regime}-{seed}"
            if model not in verified:
                verify_run(model,enc,regime,seed,data,bundle)
                training = json.loads((model/"metadata.json").read_text(encoding="utf-8"))
                if regime != "clean":
                    require(training["augmentation_sha256"] == bundle_meta["files"][f"{regime}-{seed}.jsonl"],
                            "Mismatched training augmentation")
                verified[model] = training, sha256(model/"best/model.safetensors")
            training, weights = verified[model]
            require(all(info.get(k) == v for k, v in training.items()), "Different training metadata")
            require(info["weights"]==weights,"Wrong checkpoint")
        pred=path.with_name(arm+".jsonl")
        require(info["predictions_sha256"]==sha256(pred),"Changed prediction")
        observed={}
        for r in read_rows(pred):
            require(all(r[k] in range(len(LABELS)) for k in ("base","pred")),"Invalid prediction")
            observed.setdefault(r["panel"],[]).append((r["row_id"],r["group"],r["truth"]))
        require(observed==expected,"Missing or shifted prediction")
        done.append(f"{enc}-{seed}-{arm}")
    return done


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    parser.add_argument("--bundle",type=Path,default=Path("data/transfer_v2"))
    parser.add_argument("--out",type=Path,default=Path("results/six_v1"))
    parser.add_argument("--complete",action="store_true")
    parser.add_argument("--scores-only",action="store_true",
                        help="Reconcile validation predictions without rerunning the full leakage audit")
    parser.add_argument("--models",nargs="+",choices=[*ENCODERS,"char-svm"],
                        default=["char-svm","berturk","electra"])
    parser.add_argument("--seeds",nargs="+",type=int,choices=(42,43,44),default=[42,43,44])
    parser.add_argument("--arms",nargs="+",choices=("A","B","C","D","E","guard","G"),
                        default=["A","B","C","D","E","guard","G"])
    args=parser.parse_args()
    if args.scores_only:
        verify_files(args.data, "train.jsonl", "validation_clean.jsonl", "validation.jsonl")
        check_bundle(args.data, args.bundle)
        checked=dict(scope="predictions", bundle=sha256(args.bundle/"manifest.json"))
    else:
        checked=audit_data(args.data,args.bundle)
    checked["predictions"]=audit_predictions(args.data,args.bundle,args.out)
    required={f"{m}-{s}-{a}" for m in args.models for s in args.seeds
              for a in args.arms if m!="char-svm" or a!="G"}
    require(required, "Empty audit scope")
    checked["missing"]=sorted(required-set(checked["predictions"]))
    write_json(args.out/("scores_audit.json" if args.scores_only else "audit.json"),checked)
    print("Verified",len(checked["predictions"]),"score files. Pending",len(checked["missing"]))
    if args.complete:
        require(not checked["missing"],"Runs not yet complete")
