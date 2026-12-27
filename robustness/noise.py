import math
import re

from .common import rng


ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
KINDS = ("ascii", "delete", "insert", "repeat")
RATES = (5, 10, 20)
CONDITIONS = (("clean", 0),) + tuple((kind, rate) for kind in KINDS for rate in RATES)
TOKEN = re.compile(r"https?://\S+|www\.\S+|[@#]\w+|\b[\w’']+\b", re.IGNORECASE)
ALPHABET = "abcçdefgğhıijklmnoöprsştuüvyz"
PROTECTED = {
    "degil", "degildi", "yok", "yoktu", "hayir", "asla", "hic", "hayatta", "ne", "maalesef",
}


def eligible(word, kind):
    if not word.isalpha() or len(word) < 3:
        return False
    folded = word.translate(ASCII).lower()
    if folded in PROTECTED or folded.startswith("degil"):
        return False
    if kind == "ascii":
        return word.translate(ASCII) != word
    return len(word) >= (5 if kind in ("delete", "insert") else 4)


def edit(word, kind, generator):
    if kind == "ascii":
        return word.translate(ASCII)
    # Keep the first letter and last two letters, where short Turkish suffixes can occur.
    index = generator.randrange(1, len(word) - 2)
    if kind == "delete":
        return word[:index] + word[index + 1:]
    letter = word[index]
    if kind == "insert":
        letter = generator.choice(ALPHABET.replace(letter.lower(), ""))
        if word.isupper():
            letter = letter.upper()
    return word[:index] + letter + word[index:]


def perturb(text, kind, rate, seed, row_id):
    generator = rng("noise-v1", seed, row_id, kind)
    matches = [match for match in TOKEN.finditer(text) if eligible(match[0], kind)]
    generator.shuffle(matches)
    # Stochastic rounding keeps the target rate meaningful on short texts.
    count = math.floor(len(matches) * rate / 100 + generator.random())
    replacements = [(match, edit(match[0], kind, generator)) for match in matches[:count]]
    pieces = []
    start = 0
    for match, replacement in sorted(replacements, key=lambda pair: pair[0].start()):
        pieces.extend((text[start:match.start()], replacement))
        start = match.end()
    pieces.append(text[start:])
    return "".join(pieces), len(matches), count


def variants(rows, split, seed):
    for row in rows:
        for kind, rate in CONDITIONS:
            text, eligible_words, edited_words = row["text"], 0, 0
            if kind != "clean":
                text, eligible_words, edited_words = perturb(text, kind, rate, seed, row["row_id"])
            yield dict(row, split=split, kind=kind, rate=rate, text=text,
                       eligible_words=eligible_words, edited_words=edited_words,
                       example_id=f"{row['row_id']}/{kind}/{rate}")


def augment(text, seed, row_id):
    generator = rng("train-augmentation-v1", seed, row_id)
    if generator.random() >= 0.5:
        return text
    candidates = list(KINDS)
    generator.shuffle(candidates)
    rate = generator.choice(RATES)
    for kind in candidates:
        changed, _, count = perturb(text, kind, rate, seed, row_id)
        if count:
            return changed
    return text

