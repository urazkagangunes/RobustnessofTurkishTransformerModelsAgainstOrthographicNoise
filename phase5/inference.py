"""Paired group inference using F1 numerators and denominators, independent of phase 2."""
import numpy as np
from phase5.study import BOOT, SWAP, DRAWS, require


def intervals(samples):
    require(np.isfinite(samples).all(), "Non-finite bootstrap value")
    return np.quantile(samples,[.025,.975],axis=0)


def estimate(point, samples, prefix=""):
    lo, hi = intervals(samples)
    return {prefix+"delta":float(point),prefix+"low":float(lo),prefix+"high":float(hi)}


def adjust(rows):
    """Holm correction within exactly one family, preserving original row order."""
    previous = 0.
    for i,row in enumerate(sorted(rows,key=lambda x:x["p"])):
        require(0<=row["p"]<=1, "Invalid p-value")
        previous = min(1.,max(previous,(len(rows)-i)*row["p"]))
        row["p_holm"] = previous


def dense_f1(totals, shape):
    """Last dimensions are class and [twice true positives, actual + proposed]."""
    a = totals.reshape(-1,*shape)
    return a[...,0] / np.maximum(1.,a[...,1])


class Groups:
    def __init__(self, groups, draws=DRAWS, swaps=False):
        unique, self.index = np.unique(groups,return_inverse=True)
        self.n, self.g, self.draws = len(groups), len(unique), draws
        require(self.g>1 and draws>=2,"Need groups and draws")
        self.size = np.bincount(self.index)
        self.weights = np.zeros((draws,self.g))
        rng = np.random.default_rng(BOOT)
        for start in range(0,draws,256):
            w = self.weights[start:start+256]
            picked = rng.integers(self.g, size=w.shape)
            np.add.at(w,(np.arange(len(w))[:,None],picked),1)
        self.swaps = np.random.default_rng(SWAP).integers(2,size=self.weights.shape).astype(float) if swaps else None

    def grouped(self, entries):
        require(len(entries)==self.n,"Length mismatch")
        out = np.zeros((self.g,*entries.shape[1:]))
        np.add.at(out,self.index,entries)
        return out

    def means(self, values):
        # Resample groups with their actual multiplicities. Each source has equal weight.
        summed = self.grouped(np.asarray(values).reshape(self.n,-1))
        return (self.weights @ summed)/(self.weights @ self.size)[:,None]

    def features(self, truth, pred, mask=None):
        """Shapes N, N x seeds x conditions, optional N x conditions selection."""
        require(pred.ndim==3 and pred.shape[0]==self.n and truth.shape==(self.n,)
                and np.isin(truth,range(3)).all() and np.isin(pred,range(4)).all(), "Malformed labels")
        actual = truth[:,None,None,None]==np.arange(3)
        proposed = pred[...,None]==np.arange(3)
        values = np.stack((2.*(actual & proposed),actual.astype(float)+proposed),axis=-1)
        if mask is not None:
            require(mask.shape==(self.n,pred.shape[2]) and mask.any(0).all(),"Invalid mask")
            values *= mask[:,None,:,None,None]
        return self.grouped(values).reshape(self.g,-1), values.shape[1:]

    def score(self, truth, pred, mask=None):
        mat, shape = self.features(truth,pred,mask)
        per_class = dense_f1(mat.sum(0),shape)[0]
        seeds = per_class.mean(-1)
        draws = dense_f1(self.weights @ mat,shape).mean(axis=(1,3))
        return Score(mat,shape,seeds,draws,per_class.mean(0))


class Score:
    def __init__(self, mat, shape, seeds, draws, classes):
        self.mat, self.shape, self.seeds = mat, shape, seeds
        self.draws, self.classes = draws, classes
        self.mean = seeds.mean(0)


def compare(groups, left, right, coeff):
    """Apply the same linear combination of condition scores within draw and seed."""
    require(left.shape==right.shape and groups.swaps is not None, "Invalid pair")
    coeff = np.asarray(coeff)
    per_seed = (left.seeds-right.seeds) @ coeff
    point = float(per_seed.mean())
    sampled = (left.draws-right.draws) @ coeff
    x, y = left.mat, right.mat
    moved = groups.swaps @ (y-x)
    def metric(totals):
        return dense_f1(totals,left.shape).mean(axis=(1,3)) @ coeff
    null = metric(x.sum(0)+moved)-metric(y.sum(0)-moved)
    p = (1+np.count_nonzero(np.abs(null)>=abs(point)-1e-12))/(groups.draws+1)
    return dict(**estimate(point,sampled),se=float(sampled.std(ddof=1)),p=p,
                groups=groups.g,n=groups.n,draws=groups.draws,
                **{f"seed_{42+i}":v for i,v in enumerate(per_seed)},
                seed_sd=per_seed.std(ddof=1) if len(per_seed)>1 else None)


def transition(y, before, after):
    """Separate the directions of prediction changes within each source."""
    truth = y.reshape(-1,*([1]*(before.ndim-1)))
    require(before.shape==after.shape and before.shape[0]==len(y),"Mismatched predictions")
    base, variant = before==truth, after==truth
    changed = before!=after
    pairs = [changed,base & ~variant,~base & variant,changed & ~base & ~variant]
    return np.stack([x.reshape(len(y),-1).mean(axis=1) for x in pairs],axis=1)
