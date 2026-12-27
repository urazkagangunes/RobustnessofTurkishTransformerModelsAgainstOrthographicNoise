"""Freeze or verify local artifacts without loading the final test split."""
import argparse
from hashlib import sha256 as digest
from importlib import metadata
import json
from pathlib import Path
import platform

from robustness.common import LABELS, sha256, verify_files, write_json
from robustness.transfer import check_bundle
from scripts.phase2_benchmark import ARM, BUNDLE, DATA, SETTINGS, model_root
from scripts.phase2_panel import ROOT, SELECTION
from scripts.phase2_review import OUT
from scripts.phase2_stats import CONTRASTS, RNG_SEED
from scripts.run_transfer import verify_run
from scripts.score_probes import MODEL_NAMES, SEEDS

PLAN = Path("protocol/phase2_v1.json")
LOCK = Path("protocol/phase2_lock.json")


def load(file):
    return json.loads(file.read_text(encoding="utf8"))


def environment(packages):
    versions = {"python":platform.python_version()}
    for name in ("numpy","torch","transformers","tokenizers","safetensors","accelerate","httpx"):
        versions[name] = metadata.version(name)
    for name in ("NlpToolkit-MorphologicalAnalysis","NlpToolkit-Dictionary"):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            if not packages:
                raise ValueError("Supply the morphology environment via --morph-packages") from None
            dist, = metadata.distributions(name=name, path=[str(packages.resolve())])
            versions[name] = dist.version
    return versions


def snapshot(packages):
    plan = load(PLAN)
    data = verify_files(DATA, "train.jsonl", "validation_clean.jsonl", "validation.jsonl")
    bundle = check_bundle(DATA, BUNDLE)
    panel = load(ROOT/"manifest.json")
    if (data["protocol"] != plan["data"]["internal"] or plan["data"]["labels"] != list(LABELS)
            or panel["source"] != bundle["external_source_sha256"]
            or panel["version"] != SELECTION or panel["version"] != plan["data"]["external"]
            or panel["counts"] != dict.fromkeys(LABELS, plan["data"]["main_per_class"])
            or panel["diagnostic"] != plan["data"]["review_diagnostic"]
            or panel["random_audit"] != plan["data"]["review_main_srs"]
            or panel["planning"] != sha256(Path("results/phase2a/statistics/power.csv"))
            or plan["supervised"]["seeds"] != list(SEEDS) or plan["supervised"]["trained"] != ARM
            or plan["inference"]["bootstrap_seed"] != RNG_SEED
            or plan["secondary"]["ablation_family_per_model_and_panel"] != ["-".join(c) for c in CONTRASTS]):
        raise ValueError("Plan, code or material differs from the registered design")
    files = {PLAN, SETTINGS, Path("docs/ikinci_asama.md"), Path("protocol/llm_pilot_v2.json"),
             Path("protocol/Modelfile.bilge-compat"), Path("protocol/pilot_ids.json"),
             DATA/"manifest.json", BUNDLE/"manifest.json", ROOT/"manifest.json",
             OUT/"denetim_A.html", OUT/"denetim_B.html",
             Path("results/phase2a/evaluation/validation/shared/manifest.json"),
             Path("results/validation_probes/audit.json"),
             Path("outputs/dis-denetim-v1/double/decisions.jsonl")}
    for pattern in ("requirements*.txt", "robustness/*.py", "scripts/*.py", "scripts/*.html",
                    "tests/*.py", "tests/*.cjs", "results/phase2a/statistics/*.csv",
                    "results/phase2a/sources/*.csv", "results/phase2a/sources/sources.json"):
        files.update(Path(".").glob(pattern))
    for file, expected in panel["files"].items():
        if sha256(ROOT/file) != expected:
            raise ValueError("External panel has changed")
    weights = {}
    for model in MODEL_NAMES:
        if model == "char-svm":
            continue
        for regime, arm in ARM.items():
            for seed in SEEDS:
                run = model_root(model)/f"{model}-{regime}-{seed}"
                verify_run(run, model, regime, seed, DATA, BUNDLE)
                files.add(run/"metadata.json")
                best = run/"best"
                files.update(best.glob("*.json"))
                files.update(best.glob("*.txt"))
                path = best/"model.safetensors"
                value = sha256(path)
                archive = model_root(model)/"scores"/f"{model}-{seed}"/(arm+".meta.json")
                if load(archive)["weights"] != value:
                    raise ValueError(f"Weight mismatch against validation: {run}")
                weights[path.as_posix()] = value
        print(model, "12 weights checked against validation", flush=True)
    hashed = {p.as_posix():sha256(p) for p in sorted(files)}
    encoded = json.dumps(hashed, sort_keys=True, separators=(",",":")).encode()
    return dict(protocol=plan["id"], environment=environment(packages),
                files=hashed, files_sha256=digest(encoded).hexdigest(), weights=weights,
                test_sha256_from_existing_manifest=data["file_sha256"]["test.jsonl"],
                panel_sha256=panel["files"])


def compare(expected, actual):
    if actual != expected:
        changed = [k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k)]
        for key in ("weights","files","environment"):
            if key in changed:
                a,b = expected.get(key,{}), actual.get(key,{})
                changed.extend(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        raise ValueError("Freeze mismatch: " + ", ".join(sorted(changed)))


def verify(packages=None, *, create=False):
    if not create and not LOCK.is_file():
        raise ValueError("Missing pre-evaluation lock")
    current = snapshot(packages)
    if LOCK.exists():
        compare(load(LOCK), current)
    else:
        write_json(LOCK, current)
    print("Verified", len(current["files"]), "files and", len(current["weights"]),
          "weights. Lock SHA256", sha256(LOCK))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create", action="store_true", help="Create once, never overwrite a different lock")
    parser.add_argument("--morph-packages", type=Path)
    args = parser.parse_args()
    verify(args.morph_packages, create=args.create)
