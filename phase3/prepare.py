"""Reconstruct an isolated copy of the frozen inputs without changing either returned form."""
from pathlib import Path
from collections import Counter
import json
import os
import shutil

from robustness.common import sha256, write_json
from robustness import tweet
from scripts.phase2_review import OUT, ROOT, checked_rows, prepare_forms, reconcile, review_packet
from scripts.phase2_lock import LOCK, DATA, BUNDLE, ARM, MODEL_NAMES, SEEDS, model_root

DEST = Path("results/phase3")
WORK = DEST/"run"
EXPECTED_LOCK = "4e49c711741a9715e3c52039fdebfecf65a94c25ecc2a3f3ebffe9b0c7618c20"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def stage(source):
    target = WORK/source
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if not target.samefile(source) and sha256(target) != sha256(source):
            raise ValueError(f"Staged input changed: {target}")
        return
    if source.suffix in (".safetensors", ".bin"):
        # Read-only use by the evaluator. Never train or save into this directory.
        os.link(source, target)
    else:
        shutil.copyfile(source, target)


def prepare():
    if sha256(LOCK) != EXPECTED_LOCK:
        raise ValueError("Different pre-evaluation lock")
    lock = read(LOCK)
    audit = checked_rows(ROOT, "audit.jsonl")
    answers = [OUT/f"denetim_v2_{who}_525.json" for who in "AB"]
    replies = list(map(read, answers))
    decisions, _ = reconcile(audit, replies)
    changes = [k for k,v in lock["files"].items() if sha256(k)!=v]
    completed = OUT/"denetim_B.html"
    if changes and changes != [completed.as_posix()]:
        raise ValueError(f"Unexpected source changes: {changes}")
    if changes:
        page = completed.read_text(encoding="utf-8-sig")
        packet = json.dumps(review_packet(audit,"B")[0], ensure_ascii=False)
        if packet.replace("<",r"\u003c").replace(">",r"\u003e") not in page:
            raise ValueError("B assignment changed")
        state, = [json.loads(r.removeprefix("let state=").rstrip(";")) for r in page.splitlines()
                  if r.startswith("let state=")]
        if any(state[k] != replies[1][k] for k in ("answers","quality","locked","form","reviewer")):
            raise ValueError("Completed B page and submission differ")
    stage(LOCK)
    prepare_forms(audit, WORK/OUT)
    for file, expected in lock["files"].items():
        p=Path(file)
        if p.parent != OUT:
            stage(p)
        if sha256(WORK/p) != expected:
            raise ValueError(f"Unexpected frozen input: {file}")
    for file in lock["weights"]:
        stage(Path(file))
    for folder, files in ((DATA,("train.jsonl","validation.jsonl","validation_clean.jsonl","test.jsonl")),
                          (BUNDLE,read(BUNDLE/"manifest.json")["files"]),
                          (ROOT,read(ROOT/"manifest.json")["files"]),
                          (tweet.BASE, (*tweet.FILES,"source.json"))):
        for file in files:
            stage(folder/file)
    for model in MODEL_NAMES:
        if model != "char-svm":
            for s in SEEDS:
                for arm in ARM.values():
                    stage(model_root(model)/"scores"/f"{model}-{s}"/f"{arm}.meta.json")
    for p in answers:
        stage(p)
    info = dict(protocol_sha256=EXPECTED_LOCK, changed_return_files=changes,
                originals={p.as_posix():sha256(p) for p in [*answers,completed]},
                assignments_match=True, frozen_forms_reproduced=True, pairs=len(decisions),
                answers=[len(r["answers"])+2*len(r["quality"]) for r in replies],
                status=Counter(d["status"] for d in decisions))
    target=DEST/"intake.json"
    if target.exists() and read(target) != info:
        raise ValueError("Intake already recorded with different forms")
    write_json(target,info)
    print("Prepared",WORK,"from frozen files. Submitted answers preserved.",flush=True)


if __name__ == "__main__":
    prepare()
