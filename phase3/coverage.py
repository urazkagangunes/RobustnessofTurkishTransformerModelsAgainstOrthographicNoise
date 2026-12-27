"""Independent group and sample checks. Logs contain counts and hashes only."""
from collections import Counter
import json
from pathlib import Path
import tempfile

from robustness.common import LABELS, read_rows, sha256, verify_files, write_json, write_rows
from scripts.phase2_benchmark import DATA, ROOT, checked_rows, common_sample, families
from scripts.phase2_lock import LOCK
from phase3.prepare import EXPECTED_LOCK, DEST, WORK


def require(value, message):
    if not value:
        raise ValueError(message)


def check_inputs():
    require(sha256(WORK/LOCK) == sha256(LOCK) == EXPECTED_LOCK, "Lock mismatch")
    data = WORK/DATA
    lock = json.loads(LOCK.read_text(encoding="utf8"))
    require(sha256(data/"manifest.json") == lock["files"][(DATA/"manifest.json").as_posix()],
            "Invalid data manifest")
    manifest = verify_files(data,"train.jsonl","validation_clean.jsonl","test.jsonl")
    test = read_rows(data/"test.jsonl")
    grouped = families(test, "test")
    originals = [r["clean",0] for r in grouped.values()]
    splits = [read_rows(data/f) for f in ("train.jsonl","validation_clean.jsonl")] + [originals]
    summary = {}
    seen_g, seen_ids = set(), set()
    for k,rows in zip(("train","validation","test"),splits,strict=True):
        ids, groups = {r["row_id"] for r in rows}, {r["group_id"] for r in rows}
        require(len(ids)==len(rows) and not (ids & seen_ids or groups & seen_g), "Split overlap")
        seen_ids.update(ids)
        seen_g.update(groups)
        summary[k] = dict(rows=len(rows),groups=len(groups),labels=Counter(r["label"] for r in rows))
    require(len(test)==manifest["test_variants"]==20293 and len(grouped)==1561, "Wrong test size")
    summary["test"].update(variants=len(test), distinct_text=len({r["text"] for r in test}),
                           grid_sha256=sha256(data/"test.jsonl"),overlap_with_train_or_validation_groups=0)
    sample=common_sample(test,"test")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"sample.jsonl"
        write_rows(f,sample)
        sample_hash=sha256(f)
    quota=Counter(r["label"] for r in sample if r["kind"]=="clean")
    require(quota==dict.fromkeys(LABELS,100) and len({r["group_id"] for r in sample})==300,
            "Shared sample quota mismatch")
    summary["shared"] = dict(groups=300,classes=quota,rows=len(sample),distinct_text=len({r["text"] for r in sample}),
                             sha256=sample_hash)
    sets={}
    for name in ("main","diagnostic","audit"):
        filename = name+".jsonl"
        require(sha256(WORK/ROOT/filename)==lock["panel_sha256"][filename], "External file mismatch")
        rows=checked_rows(WORK/ROOT,filename)
        sets[name]={r["row_id"] for r in rows}
        require(len(sets[name])==len(rows)==len({r["group_id"] for r in rows}), "Repeated natural groups")
        summary[name]=dict(rows=len(rows),labels=Counter(r["label"] for r in rows))
    require(not sets["main"] & sets["diagnostic"] and sets["diagnostic"] <= sets["audit"]
            and len(sets["audit"] & sets["main"])==120 and len(sets["audit"])==175,
            "External assignment mismatch")
    return summary


if __name__ == "__main__":
    result=check_inputs()
    dest=DEST/"coverage.json"
    if dest.exists():
        require(json.loads(dest.read_text(encoding="utf8"))==result,"Frozen coverage changed")
    else:
        write_json(dest,result)
    print(result)
