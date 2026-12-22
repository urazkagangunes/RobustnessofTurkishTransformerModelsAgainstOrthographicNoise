"""Offline CPU reference: character 3-5 gram TF-IDF, L2-regularized linear classifier."""
import argparse
from collections import Counter
from math import log
from pathlib import Path

import numpy as np

from robustness.common import LABELS, read_rows, sha256, verify_files
from robustness.transfer import check_bundle, load_arm, lower
from scripts.score_transfer import ARM, panels, documents, save_results


def grams(text):
    s = " "+lower(text)+" "
    return (s[i:i+n] for n in range(3,6) for i in range(len(s)-n+1))


def vectorizer(texts):
    freq = Counter()
    for s in texts:
        freq.update(set(grams(s)))
    vocab = {g:i for i,g in enumerate(sorted(g for g,count in freq.items() if count>=4))}
    idf = np.array([1+log((len(texts)+1)/(freq[g]+1)) for g in vocab],dtype=np.float32)
    def transform(batch):
        idx, values, rows = [], [], []
        for r,text in enumerate(batch):
            counts = Counter(vocab[g] for g in grams(text) if g in vocab)
            idx.extend(counts)
            values.extend(counts.values())
            rows.extend([r]*len(counts))
        idx,rows=np.array(idx,dtype=np.int32),np.array(rows,dtype=np.int32)
        tf = (1+np.log(np.array(values,dtype=np.float32)))*idf[idx]
        scale = np.sqrt(np.bincount(rows,weights=tf*tf,minlength=len(batch)))
        tf /= scale[rows]
        return idx,tf,rows,len(batch)
    return transform,len(vocab)


def project(x, weights):
    idx,tf,rows,n = x
    return np.stack([np.bincount(rows,weights=tf*col[idx],minlength=n) for col in weights],1)


def fit(x,y,size,epochs):
    """Full-batch accelerated gradient on one-vs-rest squared hinge loss."""
    idx,tf,rows,n = x
    weights = np.zeros((len(LABELS),size))
    lookahead=weights.copy()
    target = 2*np.eye(3)[y]-1
    # Bound the spectral radius of the nonnegative document Gram matrix.
    sums=np.bincount(idx,weights=tf,minlength=size)
    bound=np.bincount(rows,weights=tf*sums[idx],minlength=n).max()
    step=1/(bound+1)
    for it in range(epochs):
        residual = -target*np.maximum(0,1-target*project(x,lookahead))
        gradient = np.array([np.bincount(idx,weights=tf*r[rows],minlength=size) for r in residual.T])
        updated = lookahead-step*(gradient+lookahead)
        lookahead = updated+it/(it+3)*(updated-weights)
        weights = updated
    return weights


def run(args):
    verify_files(args.data)
    check_bundle(args.data,args.bundle)
    cells = panels(args.data,args.bundle)
    docs,maps = documents(cells,args.data,args.bundle,True)
    train = read_rows(args.data/"train.jsonl")
    clean = [r["text"] for r in train]
    y = [LABELS.index(r["label"]) for r in train]
    # Fixed features from the original training partition for all conditions.
    vectorize,size = vectorizer(clean)
    print(len(docs),"texts",size,"features",flush=True)
    test = [vectorize(docs[i:i+512]) for i in range(0,len(docs),512)]
    cache = None
    for seed in args.seeds:
        for regime, arm in ARM.items():
            if arm=="A" and cache is not None:
                p=cache
            else:
                texts = clean if arm=="A" else load_arm(train,regime,seed,args.data,args.bundle)[0]
                weights = fit(vectorize(texts),y,size,args.epochs)
                p = dict(zip(docs,np.concatenate([project(x,weights).argmax(1) for x in test]).tolist(),strict=True))
                if arm=="A":
                    cache=p
            for tag in (("A","D","guard") if arm=="A" else (arm,)):
                mapping=maps[tag if tag in maps else "raw"]
                preds={x:p[t] for x,t in mapping.items()}
                meta=dict(encoder="char-svm",seed=seed,regime=regime,epochs=args.epochs,
                          split="validation",external="provisional",vocab=size,
                          bundle=sha256(args.bundle/"manifest.json"))
                save_results(args.out/"scores"/f"char-svm-{seed}",cells,tag,preds,meta)
    from scripts.summarize_transfer import collect
    collect(args.out,"char-svm")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,default=Path("data/fsmtsad_v2"))
    ap.add_argument("--bundle",type=Path,default=Path("data/transfer_v2"))
    ap.add_argument("--out",type=Path,default=Path("results/six_v1"))
    ap.add_argument("--seeds",type=int,nargs="+",default=[42,43,44])
    ap.add_argument("--epochs",type=int,default=24)
    run(ap.parse_args())
