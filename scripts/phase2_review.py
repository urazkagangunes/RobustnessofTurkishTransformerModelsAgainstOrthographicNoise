"""Make local blind packets, then reconcile two real and independent submissions."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from robustness.common import rng, sha256, write_atomic, write_json, write_rows
from scripts.external_review import packets, resolve
from scripts.phase2_panel import ROOT, checked_rows

TRI = ("yes", "no", "unsure")
OUT = Path("outputs/dis-denetim-v2")


def review_packet(rows, reviewer):
    if reviewer not in ("A", "B") or not rows:
        raise ValueError("Invalid reviewer or empty form")
    packet, _ = packets(rows, reviewer)
    ordered = list(rows)
    rng("natural-quality-v2", reviewer).shuffle(ordered)
    pairs, key = [], {}
    for row in ordered:
        ident = hashlib.sha256(f"v2|{reviewer}|{row['row_id']}".encode()).hexdigest()[:24]
        key[ident] = row["row_id"]
        pairs.append(dict(id=ident, raw=row["text"], edited=row["corrected"]))
    if len(key) != len(rows):
        raise ValueError("Duplicate review ID")
    packet["pairs"] = pairs
    packet["form"] = "v2-" + packet["form"]
    return packet, key


def prepare_forms(rows, folder):
    template = Path(__file__).with_name("phase2_review.html").read_text(encoding="utf8")
    if template.count("/*PACKET*/null") != 1:
        raise ValueError("Invalid form template")
    for reviewer in ("A", "B"):
        payload, _ = review_packet(rows, reviewer)
        encoded = json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c").replace(">", r"\u003e")
        page = template.replace("/*PACKET*/null", encoded)
        target = folder/f"denetim_{reviewer}.html"
        if target.exists() and target.read_text(encoding="utf8") != page:
            raise ValueError("Existing form differs. Keep the version used by the reviewer.")
        write_atomic(target, lambda f: f.write(page))
        print(target, len(payload["items"]), "blind ratings;", len(rows), "pair checks")


def agreement(votes):
    n = len(votes)
    if not n:
        return dict(n=0, agreement=None, kappa=None)
    a, b = (Counter(v[i] for v in votes) for i in (0, 1))
    expected = sum(a[k]*b[k] for k in a) / n**2
    observed = sum(x == y for x, y in votes)/n
    return dict(n=n, agreement=observed, kappa=(observed-expected)/(1-expected) if expected < 1 else None)


def reconcile(rows, submissions):
    decisions, quality = [], []
    for name, obj in zip(("A", "B"), submissions, strict=True):
        form, key = review_packet(rows, name)
        if (obj.get("reviewer") != name or obj.get("form") != form["form"]
                or obj.get("locked") is not True):
            raise ValueError("Wrong review form, version or reviewer")
        q = obj.get("quality", {})
        if (set(q) != set(key) or any(not isinstance(v, dict) or set(v) != {"valid", "meaning"}
                                      or any(a not in TRI for a in v.values()) for v in q.values())):
            raise ValueError("Missing or invalid pair checks")
        quality.append({key[k]: v for k, v in q.items()})
        decisions.append(dict(obj, form=form["form"][3:]))
    outcomes, total = resolve(rows, *decisions)
    for r, src in zip(outcomes, rows, strict=True):
        r["role"] = src["role"]
        r["checks"] = [q[r["row_id"]] for q in quality]
        r["eligible"] = (r["status"] == "preserved" and
                         all(v == "yes" for q in r["checks"] for v in q.values()))
    for role in ("main", "diagnostic"):
        group = [r for r in outcomes if r["role"] == role]
        total[role] = dict(n=len(group), status=Counter(r["status"] for r in group),
                           eligible=sum(r["eligible"] for r in group),
                           sentiment=agreement([(a, b) for r in group for a, b in zip(*r["decisions"])]),
                           **{k: agreement([tuple(q[k] for q in r["checks"]) for r in group])
                              for k in ("meaning", "valid")})
    return outcomes, total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--returns", type=Path, nargs=2, metavar=("A", "B"))
    args = parser.parse_args()
    rows = checked_rows(args.panel, "audit.jsonl")
    if args.returns:
        dest = args.out/"double"
        if dest.exists():
            raise ValueError("Preserve the existing results and use a fresh --out")
        results, summary = reconcile(rows, [json.loads(p.read_text(encoding="utf-8-sig")) for p in args.returns])
        summary["inputs"] = [sha256(p) for p in args.returns]
        summary["panel_sha256"] = sha256(args.panel/"audit.jsonl")
        write_rows(dest/"decisions.jsonl", results)
        summary["decisions_sha256"] = sha256(dest/"decisions.jsonl")
        write_json(dest/"summary.json", summary)
        print(summary)
    else:
        prepare_forms(rows, args.out)
