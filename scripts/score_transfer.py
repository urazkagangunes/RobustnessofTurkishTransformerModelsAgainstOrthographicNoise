"""Score matched validation panels and a provisional, out-of-corpus natural pilot."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from robustness.common import LABELS, read_rows, sha256, verify_files, write_csv, write_json, write_rows
from robustness.report import statistics
from robustness.transfer import Corrector, check_bundle, lexicon, protected_change
from robustness.tweet import model_inputs

ARM = {"clean":"A", "random":"B", "empirical":"C", "noascii":"E"}


def panels(data, bundle):
    cells = defaultdict(list)
    clean = {r["row_id"]: r for r in read_rows(data/"validation_clean.jsonl")}
    def put(key, row, first, second):
        cells[key].append((row["row_id"],row["group_id"],LABELS.index(row["label"]),first,second))
    for r in read_rows(data/"validation.jsonl"):
        x, y = clean[r["row_id"]]["text"], r["text"]
        if r["kind"] == "clean":
            put("original",r,x,x)
            continue
        name = f'{r["kind"]}-{r["rate"]:02d}'
        put("grid/"+name,r,x,y)
        if x != y:
            put("changed/"+name,r,x,y)
    for name in ("matched","morph"):
        for p in read_rows(bundle/(name+".jsonl")):
            r = clean[p["row_id"]]
            for k, y in p["probes"].items():
                put(name+"/"+k,r,r["text"],y)
                if name == "morph" and "negation" in p["probes"]:
                    put("negated/"+k,r,r["text"],y)
    for r in read_rows(bundle/"external.jsonl"):
        put("external/provisional",r,r["corrected"],r["text"])
    return dict(cells)


def documents(cells, data, bundle, control, *, valid_forms=None):
    docs = sorted({s for pairs in cells.values() for *_,x,y in pairs for s in (x,y)})
    mappings = {"raw":dict(zip(docs,docs))}
    if control:
        corrector = Corrector(lexicon(read_rows(data/"train.jsonl")))
        valid = (set(json.loads((bundle/"valid.json").read_text(encoding="utf-8")))
                 if valid_forms is None else valid_forms)
        def veto(w, t):
            return protected_change(w,t,valid)
        mappings["D"] = {x:corrector.fix(x) for x in docs}
        mappings["guard"] = {x:corrector.fix(x,veto) for x in docs}
    return sorted(set().union(*(v.values() for v in mappings.values())),key=lambda x:(len(x),x)), mappings


def score_model(path, texts, batch_size, cpu, *, encoder, max_length):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() and not cpu else "cpu"
    model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True)
    if tuple(model.config.id2label[i] for i in range(3)) != LABELS:
        raise ValueError("Unexpected label mapping")
    model.to(device).eval()
    tokenizer = AutoTokenizer.from_pretrained(path,local_files_only=True)
    logits, lengths = {}, {}
    with torch.inference_mode():
        for i in range(0,len(texts),batch_size):
            batch = texts[i:i+batch_size]
            enc = tokenizer(model_inputs(batch, encoder), padding=True, truncation=True,
                            max_length=max_length, return_tensors="pt")
            lengths.update(zip(batch,enc["attention_mask"].sum(1).tolist()))
            logits.update(zip(batch,model(**enc.to(device)).logits.cpu().numpy()))
            if i % (batch_size*200) == 0:
                print(device,i,len(texts),flush=True)
    return logits,lengths


def predict(arm, logits, lengths, mappings):
    raw = {s:int(z.argmax()) for s,z in logits.items()}
    yield arm,{x:raw[x] for x in mappings["raw"]}
    if arm != "A":
        return
    yield "D",{x:raw[y] for x,y in mappings["D"].items()}
    yield "guard",{x:raw[y] for x,y in mappings["guard"].items()}
    # G: only favor a guarded correction when fragmentation strictly decreases.
    # Deterministic cap preserves at least 25% of the original logits.
    fused = {}
    for x,y in mappings["guard"].items():
        gain = lengths[x]-lengths[y]
        weight = min(.75, gain/(1+gain)) if gain>0 else 0.
        fused[x] = int(((1-weight)*logits[x]+weight*logits[y]).argmax())
    yield "G",fused


def scores(y, p):
    return statistics(np.bincount(4*y+p,minlength=12).reshape(3,4))


def summarize(key, pairs, predictions):
    y = np.array([r[2] for r in pairs])
    p = np.array([predictions[r[3]] for r in pairs])
    q = np.array([predictions[r[4]] for r in pairs])
    first, second = scores(y,p), scores(y,q)
    correct = y == p
    harmed, fixed = int((correct & (p!=q)).sum()), int((~correct & (q==y)).sum())
    row = dict(panel=key,n=len(y),groups=len(set(r[1] for r in pairs)),
               base_f1=first[0],f1=second[0],drop=first[0]-second[0],
               accuracy=second[1],negative=second[2],neutral=second[3],positive=second[4],
               flips=int((p!=q).sum()),harmed=harmed,corrected=fixed,
               wrong_to_wrong=int(((p!=q)&(y!=p)&(y!=q)).sum()),
               harm_rate=harmed/correct.sum() if correct.any() else None,
               repair_rate=fixed/(~correct).sum() if (~correct).any() else None)
    return row


def save_results(out, cells, arm, preds, metadata):
    out.mkdir(parents=True,exist_ok=True)
    metrics = [summarize(k,rows,preds) for k,rows in cells.items()]
    compact = (dict(panel=k,row_id=i,group=g,truth=y,base=preds[x],pred=preds[t])
               for k,rows in cells.items() if not k.startswith("changed/") for i,g,y,x,t in rows)
    write_rows(out/f"{arm}.jsonl",compact)
    write_csv(out/f"{arm}.csv",list(metrics[0]),metrics)
    write_json(out/f"{arm}.meta.json",dict(metadata,arm=arm,
                                           predictions_sha256=sha256(out/f"{arm}.jsonl")))
    print(arm, {m["panel"]:round(float(m["f1"]),4) for m in metrics if m["panel"] in
                ("original","matched/ascii","external/provisional","morph/root","morph/suffix")},flush=True)


def main(args):
    from scripts.run_transfer import verify_run
    verify_files(args.data)
    check_bundle(args.data,args.bundle)
    meta = json.loads((args.model_dir/"metadata.json").read_text(encoding="utf-8"))
    enc,seed,regime = meta["encoder"],meta["seed"],meta["regime"]
    verify_run(args.model_dir,enc,regime,seed,args.data,args.bundle)
    target=args.out/"scores"/f"{enc}-{seed}"
    arm=ARM[regime]
    cells = panels(args.data,args.bundle)
    texts, mappings = documents(cells,args.data,args.bundle,arm=="A")
    meta.update(external="provisional",split="validation",bundle=sha256(args.bundle/"manifest.json"),
                weights=sha256(args.model_dir/"best/model.safetensors"))
    logits,lengths = score_model(args.model_dir/"best",texts,args.batch_size,args.cpu,
                                 encoder=enc,max_length=meta["max_length"])
    for tag,preds in predict(arm,logits,lengths,mappings):
        save_results(target,cells,tag,preds,meta)
    from scripts.summarize_transfer import collect
    collect(args.out,enc)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--model-dir",type=Path,required=True)
    ap.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle",type=Path,default=Path("data/transfer_v2"))
    ap.add_argument("--out",type=Path,default=Path("results/six_v1"))
    ap.add_argument("--cpu",action="store_true")
    ap.add_argument("--batch-size",type=int,default=24)
    main(ap.parse_args())
