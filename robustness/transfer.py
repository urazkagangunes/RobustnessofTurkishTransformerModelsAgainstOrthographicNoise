"""Training-only correction lexicon, matched perturbations and paired probes."""
import json
import re
from collections import Counter, defaultdict
from functools import lru_cache

from .common import read_rows, rng, sha256
from .noise import ASCII, ALPHABET, KINDS, PROTECTED, TOKEN, eligible

TR_CASE = str.maketrans("Iİ", "ıi")
TRANSFER_ARMS = ("random", "empirical", "noascii")
NEG = re.compile(r"m[aeıiuü](?:d[ıiuü]|z|yor|y[ae]|m|k|$)|m[ıiuü]yor|s[ıiuü]z")


def protected_change(w, target, recognized):
    """Reject recognized sources and potential polarity-sensitive repairs."""
    if w in recognized or target not in recognized:
        return True
    for form in (w, target):
        folded = form.translate(ASCII)
        if (folded in PROTECTED or folded.startswith(("degil", "yok", "hayir"))
                or NEG.search(form) or NEG.search(folded)):
            return True
    return False


def check_bundle(data, bundle):
    meta = json.loads((bundle/"manifest.json").read_text(encoding="utf-8"))
    if meta["base_manifest"] != sha256(data/"manifest.json"):
        raise ValueError("Transfer data belongs to a different benchmark")
    for name, digest in meta["files"].items():
        if sha256(bundle/name) != digest:
            raise ValueError(f"Modified transfer file: {name}")
    return meta


def load_arm(rows, arm, seed, data, bundle):
    if arm not in TRANSFER_ARMS or not bundle:
        raise ValueError("Transfer training requires a prepared --bundle")
    meta = check_bundle(data, bundle)
    name = f"{arm}-{seed}.jsonl"
    if name not in meta["files"]:
        raise ValueError("Missing registered training condition")
    texts = []
    for base, altered in zip(rows, read_rows(bundle/name), strict=True):
        if base["row_id"] != altered["row_id"]:
            raise ValueError("Mismatched training inputs")
        if arm == "noascii" and altered["kind"] == "ascii":
            raise ValueError("Held-out corruption in training")
        texts.append(altered["text"])
    return texts, meta["files"][name]


def lower(s):
    return s.translate(TR_CASE).lower()


def recase(surface, target):
    if surface.isupper():
        return target.translate(str.maketrans("iı", "İI")).upper()
    if surface.istitle():
        return recase("A", target[0]) + target[1:]
    return target


def lexicon(rows):
    return Counter(lower(m[0]) for r in rows for m in TOKEN.finditer(r["text"])
                   if m[0].isalpha() and 3 <= len(m[0]) <= 28)


class Corrector:
    """Only unambiguous, frequent, training-attested neighbors. No test frequencies."""
    def __init__(self, counts, floor=5):
        self.known = counts
        self.deletions = defaultdict(set)
        self.ascii = defaultdict(set)
        self.targets = set()
        for w, count in counts.items():
            if count < floor or len(w) < 4:
                continue
            self.targets.add(w)
            if w.translate(ASCII) != w:
                self.ascii[w.translate(ASCII)].add(w)
            for j in range(1, len(w)-1):
                self.deletions[w[:j]+w[j+1:]].add(w)

    @lru_cache(maxsize=100000)
    def candidate(self, w):
        if not w.isalpha() or not 4 <= len(w) <= 26 or w in self.known:
            return None
        candidates = {v: "delete" for v in self.deletions.get(w, ())}
        for v in self.ascii.get(w.translate(ASCII), ()):
            if all(a in (b, b.translate(ASCII)) for a, b in zip(w, v)):
                candidates[v] = "ascii"
        for j in range(1, len(w)-1):
            v = w[:j]+w[j+1:]
            if v in self.targets:
                candidates[v] = "repeat" if w[j] in (w[j-1], w[j+1]) else "insert"
        if len(candidates) == 1:
            return next(iter(candidates.items()))
        return None

    def fix(self, text, protect=None):
        def replace(m):
            w = lower(m[0])
            result = self.candidate(w)
            if result is None or (protect and protect(w, result[0])):
                return m[0]
            return recase(m[0], result[0])
        return TOKEN.sub(replace, text)


def edits(text):
    """All positions support every arm, including single-letter ASCII folding."""
    for match in TOKEN.finditer(text):
        w = match[0]
        if not eligible(w, "delete") or not eligible(w, "ascii"):
            continue
        for j in range(1, len(w)-2):
            if w[j].translate(ASCII) != w[j]:
                yield match.start()+j


def change(text, i, kind, gen):
    c = text[i]
    if kind == "ascii":
        repl = c.translate(ASCII)
        if c == repl:
            raise ValueError("Position cannot be folded")
    elif kind == "delete":
        repl = ""
    elif kind == "repeat":
        repl = c+c
    elif kind == "insert":
        options = [a for a in ALPHABET if a not in lower(text[max(0, i-1):i+1])]
        repl = recase(c, gen.choice(options))+c
    else:
        raise ValueError(kind)
    return text[:i]+repl+text[i+1:]


def paired_training(row, seed, histogram):
    """One aligned edit per selected row. E excludes deliberate ASCII operations."""
    text = row["text"]
    gen = rng("transfer-locus-v1", seed, row["row_id"])
    if gen.random() >= 0.5 or not (positions := list(edits(text))):
        return {}
    i = gen.choice(positions)
    weights = [histogram.get(k, 0)+1 for k in KINDS]
    u = rng("transfer-type-v1", seed, row["row_id"]).random()
    def pick(kinds, ws):
        total = sum(ws)
        partial = 0
        for kind, weight in zip(kinds, ws, strict=True):
            partial += weight
            if partial > u*total:
                return kind
        return kinds[-1]
    kinds = {"random": pick(KINDS, [1]*4), "empirical": pick(KINDS, weights),
             "noascii": pick(KINDS[1:], weights[1:])}
    return {arm: (kind, change(text, i, kind, rng("insert-letter-v1", seed, row["row_id"])), i)
            for arm, kind in kinds.items()}


def common_probes(row):
    if not (positions := list(edits(row["text"]))):
        return {}
    gen = rng("matched-v1", row["row_id"])
    i = gen.choice(positions)
    return {kind: change(row["text"], i, kind, gen) for kind in KINDS}


def parse_boundaries(analyses, word):
    """Accept only identical surface root and negation boundaries across all parses."""
    choices = set()
    for root, tags, steps in analyses:
        if not word.startswith(root) or not root.isalpha():
            return None
        neg = None
        if "+NEG" in tags:
            parts = re.findall(r"Negativema\(([^\)]+)\)", steps)
            if len(parts) != 1 or not word.startswith(parts[0]) or parts[0] != root+parts[0][-2:]:
                return None
            if parts[0][-2:] not in ("me", "ma"):
                return None
            neg = len(parts[0])
        choices.add((len(root), neg))
    if len(choices) == 1:
        root, neg = next(iter(choices))
        if root >= 3 and len(word)-(neg or root) >= 2:
            return root, neg
    return None


def morphology_probes(row, boundaries):
    """Repeat a single letter per region. Keep ambiguous and unattested forms out."""
    gen = rng("morph-v1", row["row_id"])
    text = row["text"]
    options = []
    for m in TOKEN.finditer(text):
        w = lower(m[0])
        if not (limits := boundaries.get(w)):
            continue
        root, neg = limits
        regions = {"root": (1, root), "suffix": (neg or root, len(w))}
        if neg:
            regions["negation"] = (root, neg)
        positions = {}
        for name, (start, end) in regions.items():
            valid = [j for j in range(start, end)
                     if w[j] != w[j-1] and w[j] != w[j+1:j+2]]
            if not valid:
                break
            positions[name] = m.start()+gen.choice(valid)
        if len(positions) == len(regions):
            options.append((bool(neg), positions, m[0], root, neg))
    if not options:
        return {}, {}
    _, pos, token, root, neg = gen.choice([o for o in options if o[0]] or options)
    return ({region: change(text, i, "repeat", gen) for region, i in pos.items()},
            dict(token=token, root_end=root, negation_end=neg, positions=pos))
