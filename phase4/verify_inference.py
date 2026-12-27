"""Reproduce paired test statistics using F1 numerators and denominators, without confusion matrices."""
import numpy as np

from phase3.verify import table, check_num
from phase4.jev import ART, PROJECT, LOCK, TARGET
from phase4.status import load, require
from robustness.common import LABELS, read_rows, sha256


def features(runs, truth):
    predictions = np.stack([runs[s] for s in sorted(runs)], axis=1)
    proposed = predictions[..., None] == LABELS
    actual = truth[:, None, None, None] == LABELS
    # F1 for a class equals twice the number of hits divided by true plus proposed counts.
    pairs = np.stack((2.0*(actual & proposed), actual.astype(float)+proposed), axis=-1)
    return np.broadcast_to(pairs, (300, 3, 12, 3, 2)).reshape(300, -1).copy()


def scores(totals):
    counts = totals.reshape(-1, 3, 12, 3, 2)
    return (counts[..., 0]/np.maximum(1, counts[..., 1])).mean(axis=(1, 2, 3))


def verify(stage):
    folder = stage/"test/shared"
    manifest = load(stage/"verified.json")
    lock = PROJECT/"protocol/phase2_lock.json"
    plan = "protocol/phase2_v1.json"
    require(sha256(lock) == LOCK == manifest["protocol_sha256"]
            and sha256(PROJECT/plan) == load(lock)["files"][plan], "Protocol mismatch")
    require(sha256(folder/"test.jsonl") == manifest["benchmark_sha256"] == TARGET and
            sha256(folder/"comparison_audit.json") == manifest["audit_sha256"], "Sample mismatch")
    require(all(sha256(folder/f) == h for f,h in manifest["reports"].items()), "Changed table")
    rows = read_rows(folder/"test.jsonl")
    groups = sorted({r["group_id"] for r in rows})
    conditions = sorted({(r["kind"], r["rate"]) for r in rows if r["kind"] != "clean"})
    index = {(r["group_id"], (r["kind"],r["rate"])):r for r in rows}
    truth = np.array([index[g,("clean",0)]["label"] for g in groups])
    ids = [[index[g,k]["example_id"] for k in conditions] for g in groups]
    stored = {}
    for name, expected in manifest["files"].items():
        path = folder/"predictions"/name
        require(sha256(path) == expected, "Changed predictions")
        meta = load(path.with_suffix(".meta.json"))
        values = {r["example_id"]:r["prediction"] for r in read_rows(path)}
        stored.setdefault(meta["system"], {})[meta["seed"]] = np.array(
            [[values[i] for i in family] for family in ids])

    cfg = load(PROJECT/plan)["inference"]
    draws = np.random.default_rng(cfg["bootstrap_seed"]).integers(300, size=(10000,300))
    weights = np.stack([np.bincount(row, minlength=300) for row in draws]).astype(float)
    swaps = np.random.default_rng(cfg["swap_seed"]).integers(2, size=(10000,300)).astype(float)
    anchor = features(stored["berturk"], truth)
    bootstrap = scores(weights @ anchor)
    records = table(folder/"shared_tests.csv")
    require(len(records) == manifest["system_count"]-1 and
            {r["contrast"] for r in records} == {s+"-berturk" for s in stored if s!="berturk"},
            "Incomplete contrasts")
    for row in records:
        system = row["contrast"].removesuffix("-berturk")
        other = features(stored[system], truth)
        delta = (scores(other.sum(0))-scores(anchor.sum(0))).item()
        sampled = scores(weights @ other)-bootstrap
        low, high = np.percentile(sampled, [2.5,97.5])
        exchanged = swaps @ (other-anchor)
        null = scores(other.sum(0)-exchanged)-scores(anchor.sum(0)+exchanged)
        p = (1+np.count_nonzero(np.abs(null) >= abs(delta)-1e-12))/10001
        for key, value in dict(delta=delta, low=low, high=high, se=sampled.std(ddof=1), p=p).items():
            check_num(row[key], value, f"{system} / {key}")
    print("Reproduced", len(records), "paired contrasts and intervals in", stage.name)


if __name__ == "__main__":
    for base in (ART/"local", ART/"full"):
        if (base/"verified.json").exists():
            verify(base)
