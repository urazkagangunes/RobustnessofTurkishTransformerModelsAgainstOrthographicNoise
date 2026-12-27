"""Read the locked project artifacts without touching the test or inference workspaces."""
from collections import defaultdict
from pathlib import Path
import numpy as np

from phase3.prepare import DEST, WORK, EXPECTED_LOCK, DATA, ROOT, OUT, read
from phase3.verify import table, check_num, panel_inputs
from phase4.verify_inference import verify as verify_shared
from robustness.common import LABELS, sha256, read_rows, write_csv
from robustness.noise import KINDS
from robustness.transfer import common_probes
from scripts.phase2_benchmark import panel_name
from scripts.phase2_review import reconcile
from scripts.seed_metrics import GRID, expected_runs
from scripts.score_probes import SEEDS, MODEL_NAMES

BASE = DEST/"evaluation"
FULL = Path("results/phase4/full")
SHARED = FULL/"test/shared"
REPORT = Path("results/phase5")
PLAN = Path("protocol/phase2_v1.json")
MODELS = ("berturk", "electra", "turkishbertweet", "char-svm")
MAIN = "external/main"
DIAG = "external/diagnostic"
MATCHED = tuple("matched/"+kind for kind in KINDS)
PANELS = ("original", *GRID)
FAMILIES = ("C-B","B-A","E-A","D-A","guard-D","G-guard")
DRAWS = 10000
BOOT = 20261222
SWAP = 20261223


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write(folder, name, rows):
    require(len(rows)>0, name+" is empty")
    require(all(r.keys()==rows[0].keys() for r in rows), name+" column mismatch")
    write_csv(folder/(name+".csv"),list(rows[0]),rows)


def indexed(rows, *keys):
    data = {tuple(r[k] for k in keys):r for r in rows}
    require(len(data)==len(rows), "Nonunique table key "+str(keys))
    return data


def arms(m):
    return tuple("ABCDE")+("guard",)+(() if m=="char-svm" else ("G",))


def inputs():
    from phase3.coverage import check_inputs
    lock = Path("protocol/phase2_lock.json")
    require(sha256(lock)==sha256(WORK/lock)==EXPECTED_LOCK, "Changed protocol lock")
    frozen = read(lock)["files"]
    for name,digest in frozen.items():
        if name.startswith(("scripts/", "robustness/", "protocol/", "docs/", "tests/")):
            require(sha256(name)==digest,"Source has changed "+name)
    cfg = read(PLAN)
    coverage = check_inputs()
    require(coverage==read(DEST/"coverage.json"),"Different cohorts")
    require(cfg["primary"]["model"]=="berturk" and cfg["primary"]["contrast"]=="C-B"
            and cfg["primary"]["alpha"]==.05 and tuple(cfg["supervised"]["seeds"])==SEEDS
            and cfg["inference"]["bootstrap_seed"]==BOOT and cfg["inference"]["swap_seed"]==SWAP
            and tuple(cfg["secondary"]["ablation_family_per_model_and_panel"])==FAMILIES
            and set(MODELS)==set(MODEL_NAMES), "Plan settings")
    for name,digest in read(WORK/ROOT/"manifest.json")["files"].items():
        require(sha256(WORK/ROOT/name)==digest, "Changed external panel "+name)
    for split in ("test","external"):
        old = read(DEST/f"verified_{split}.json")
        require(old["protocol_sha256"]==EXPECTED_LOCK and old["split"]==split and
                old["files"]==len(old["predictions"])==81, "Different stage 3 run")
        refs,signature = panel_inputs(split)
        require(signature==old["benchmark"],"Changed benchmark")
        if split=="external":
            require(signature==frozen[(ROOT/"manifest.json").as_posix()],"Wrong external sample")
        for name,digest in old["aggregate_files"].items():
            require(sha256(BASE/split/name)==digest, "Changed aggregate "+name)
        wanted = {f"scores/{m}-{s}/{a}.jsonl" for m,a,s in expected_runs(SEEDS)}
        require(wanted==set(old["predictions"]), "Unexpected run inventory")
    audit = read(DEST/"verified_review.json")
    require("confirmed independent" in audit["status"] and
            sha256(BASE/"external/review.csv")==audit["review_sha256"], "Wrong review")
    forms = [OUT/f"denetim_v2_{i}_525.json" for i in "AB"]
    require([sha256(f) for f in forms]==audit["submission_sha256"], "Modified forms")
    decisions, agreement = reconcile(read_rows(WORK/ROOT/"audit.jsonl"), [read(f) for f in forms])
    file = DEST/"forms/independent/decisions.jsonl"
    require(sha256(file)==audit["decisions_sha256"] and decisions==read_rows(file), "Review mismatch")
    full = read(FULL/"verified.json")
    require(full["scope"]=="full" and full["system_count"]==9 and len(full["files"])==17
            and len(full["selected"])==5 and coverage["shared"]["sha256"]==full["benchmark_sha256"]
            and full["controls_sha256"]==sha256(DEST/"verified_test.json")
            and all(s["finished"] and s["completed"]==2280 for s in full["selected"].values()),
            "Incomplete nine-system run")
    verify_shared(FULL)
    return decisions, agreement


def panels():
    refs, _ = panel_inputs("test")
    base = refs["original"]
    originals = {k:(g,t) for k,g,t in base}
    require(len(base)==len(originals)==1561 and len({r[1] for r in base})==899
            and all(refs[k]==base for k in GRID), "Unpaired internal data")
    texts = defaultdict(list)
    probes = []
    for r in read_rows(WORK/DATA/"test.jsonl"):
        texts[panel_name(r)].append(r["text"])
        if r["kind"]=="clean":
            variants = common_probes(r)
            if variants:
                probes.append((r, variants))
                for k in KINDS:
                    refs["matched/"+k].append((r["row_id"],r["group_id"],LABELS.index(r["label"])))
    # Morphology membership is already recorded in the hash-verified test scores.
    for r in read_rows(BASE/"test/scores/berturk-42/A.jsonl"):
        if r["panel"].startswith(("morph/","negated/")):
            key = r["row_id"]
            refs[r["panel"]].append((key,*originals[key]))
    require(len(probes)==1447 and all(len(set(rows))==len(rows) for rows in refs.values()),
            "Probe identities")
    masks = {k:np.array(texts[k])!=np.array(texts["original"]) for k in GRID}
    ext,_ = panel_inputs("external")
    require(len(ext[MAIN])==765 and len(ext[DIAG])==55 and
            len(set(x[1] for k in ext for x in ext[k]))==820,"External groups")
    return {"test":refs,"external":ext}, masks, probes


def labels(ref):
    return np.array([r[2] for r in ref]), np.array([r[1] for r in ref])


def predictions(split, model, refs):
    from scripts.phase2_analysis import aligned
    hashes = read(DEST/f"verified_{split}.json")["predictions"]
    ids = {r[0]:i for i,r in enumerate(refs.get("original", []))}
    idx = {k:[ids[r[0]] for r in rows] for k,rows in refs.items()} if ids else {}
    all_arms = {}
    for arm in arms(model):
        entries = []
        for s in SEEDS:
            name = f"scores/{model}-{s}/{arm}.jsonl"
            path = BASE/split/name
            require(sha256(path)==hashes[name],"Changed predictions "+name)
            entries.append(aligned(path,refs))
        values = {k:np.stack([v[k] for v in entries],axis=1) for k in refs}
        for k,indices in idx.items():
            require(np.array_equal(values[k][:,:,0],values["original"][indices,:,1]),
                    "Reference predictions differ "+k)
        all_arms[arm] = values
    return all_arms
