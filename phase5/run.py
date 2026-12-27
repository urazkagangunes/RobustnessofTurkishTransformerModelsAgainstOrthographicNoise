"""Rebuild all aggregate statistics from the frozen predictions. No model or service calls."""
from collections import defaultdict
from pathlib import Path
import os
from tempfile import TemporaryDirectory

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key]="1"
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")

import numpy as np
from robustness.common import write_json
from phase5.study import (BASE, FULL, DEST, REPORT, MODELS, MAIN, GRID, PLAN, EXPECTED_LOCK, SEEDS,
                          BOOT, SWAP, DRAWS, inputs, panels, labels, predictions, table, write,
                          require, sha256, read)
from phase5.effects import primary_panel, shared
from phase5.inference import Groups
from phase5.review import reviewer_intervals, sensitivity
from phase5.language import features, joint, morphology, language_groups

COUNTS = dict(contrasts=46, adjusted=4, paired_baseline=46, performance=63, noise=96,
              shared_tests=8, regions=81, joint=27, restoration=8, subgroups=92,
              agreement=3, review=64, reference_difference=24, label_transitions=18,
              influence=4, class_effects=12)
CODE = tuple(Path("phase5")/(name+".py") for name in ("run","study","effects","inference","review","language"))
RECEIPTS = (PLAN,DEST/"verified_test.json",DEST/"verified_external.json",DEST/"verified_review.json",
            FULL/"verified.json",DEST/"coverage.json")


def digests(paths):
    return {p.as_posix():sha256(p) for p in paths}


def load_results():
    manifest = read(REPORT/"verified.json")
    require(manifest["protocol"]==EXPECTED_LOCK and manifest["inputs"]==digests(RECEIPTS)
            and manifest["source"]==digests(CODE),"Analysis inputs changed. Re-run phase5.run")
    data = {}
    for key,count in COUNTS.items():
        path = REPORT/(key+".csv")
        require(sha256(path)==manifest["tables"][key]["sha256"], "Changed result "+key)
        data[key] = table(path)
        require(len(data[key])==count==manifest["tables"][key]["rows"], "Incomplete table "+key)
    return data


def run():
    receipts,source = digests(RECEIPTS),digests(CODE)
    decisions,archived = inputs()
    refs,masks,probes = panels()
    out = defaultdict(list)
    reviewer_intervals(decisions,archived,out)
    print("Verified independent submissions and study cohorts",flush=True)
    for split in ("external","test"):
        if split=="test":
            print("Rebuilding matched token, morphology and repair features offline",flush=True)
            feat = features(probes,out)
        cohort = refs[split]
        groups = Groups(labels(cohort[MAIN if split=="external" else "original"])[1],swaps=True)
        for model in MODELS:
            data = predictions(split,model,cohort)
            primary_panel(split,model,cohort,data,masks,groups,out)
            if split=="external":
                sensitivity(model,decisions,cohort,data,out)
            else:
                joint(model,cohort,data,out)
                morphology(model,cohort,data,out)
                language_groups(model,cohort,data["A"],feat,out)
            print("Verified",split,model,"groups",groups.g,flush=True)
        del groups
    shared(out)
    require({k:len(v) for k,v in out.items()}==COUNTS,"Unexpected table sizes")
    require(len([r for r in out["contrasts"] if r["role"]=="primary"])==1,"Primary test count")
    require(receipts==digests(RECEIPTS) and source==digests(CODE),"Input changed during run")
    manifest = dict(protocol=EXPECTED_LOCK,inputs=receipts,source=source,seeds=SEEDS,
                    bootstrap_seed=BOOT,swap_seed=SWAP,draws=DRAWS,numpy=np.__version__,
                    tables={},paired_checks=dict(supervised=46,adjusted=4,shared=8),
                    hypothesis_count=1,unit="source group, fixed training seeds",
                    grid=GRID,cohorts=read(DEST/"coverage.json"))
    REPORT.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=REPORT) as tmp:
        folder = Path(tmp)
        for key,rows in out.items():
            for r in rows:
                require(all(np.isfinite(v) for v in r.values() if isinstance(v,(float,np.floating))),
                        "Non-finite result "+key)
            write(folder,key,rows)
            manifest["tables"][key]=dict(rows=len(rows),sha256=sha256(folder/(key+".csv")))
        for key in out:
            name=key+".csv"
            (folder/name).replace(REPORT/name)
        write_json(REPORT/"verified.json",manifest)
    print("Verified",len(load_results()),"aggregate tables, 58 paired tests, 162 supervised and 17 shared files")


if __name__=="__main__":
    run()
