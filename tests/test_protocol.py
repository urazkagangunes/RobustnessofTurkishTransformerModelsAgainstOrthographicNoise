import csv
import json
import tempfile
import unittest
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

from robustness.__main__ import parser
from robustness.common import LABELS, read_rows, rng, sha256, verify_files, write_csv, write_json, write_rows
from robustness.data import assign_splits, features, group_rows, similar_pairs
from robustness.encoders import predict
from robustness.leakage import check_training, fingerprint, matches
from robustness.review import reconcile, score_review, write_blind_review


class SplitTests(unittest.TestCase):
    def test_final_test_requires_an_explicit_split(self):
        cli = parser()
        for command in ["llm --system bilge", "predict --model-dir model", "report --predictions scores"]:
            args = command.split() + ["--output", "pred.jsonl", "--data", "data"]
            self.assertEqual(cli.parse_args(args).split, "validation")
            self.assertEqual(cli.parse_args(args + ["--split", "test"]).split, "test")

    def test_search_and_cross_check_match_brute_force(self):
        generator = rng("corpus")
        keys = {i: " ".join(generator.choices(["aaa", "xyz", "abc", "def", "ooo", "aa", "x"],
                                             k=generator.randint(1, 10))) for i in range(70)}
        for width, cutoff in [(4, .5), (3, .5), (0, .7), (4, .8), (3, 1.)]:
            sets = {i: features(text, width) for i, text in keys.items()}
            expected = {(i, j) for i, j in combinations(keys, 2) if sets[i] and sets[j] and
                        len(sets[i] & sets[j]) / len(sets[i] | sets[j]) >= cutoff}
            found = {tuple(sorted(pair)) for pair in similar_pairs(keys, width, cutoff)}
            self.assertEqual(expected, found)
            self.assertEqual(matches(list(keys.values())[:35], list(keys.values())[35:], width, cutoff),
                             sum(i < 35 <= j for i, j in expected))

    def test_word_order_family_links_and_pilot_exposure_propagate(self):
        rows = [dict(row_id=str(i), text=text, label=LABELS[i], families=families)
                for i, (text, families) in enumerate([
                    ("ben bu filmi çok sevdim", []), ("filmi sevdim ben çok bu", ["derived"]),
                    ("Beklenmedik final", ["derived"])])]
        groups = group_rows(rows, .99)
        self.assertEqual(len(groups), 1)
        for i in range(120):
            groups.append([dict(row_id=f"r{i}", group_id=f"r{i}", label=LABELS[i % 3])])
        dev = {f"r{i}" for i in range(20)}
        parts, _ = assign_splits(groups, 42, {"0"}, dev)
        self.assertTrue(all(r in parts["train"] for r in rows))
        self.assertFalse(dev.intersection(r["row_id"] for r in parts["test"]))

    def test_augmented_text_cannot_equal_a_held_out_variant(self):
        with self.assertRaisesRegex(ValueError, "collide"):
            check_training(["Guzel URUN!"], {fingerprint("Güzel ürün")})

    def test_changed_input_and_wrong_checkpoint_are_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            train = data / "train.jsonl"
            train.write_text("original", encoding="utf-8")
            write_json(data / "manifest.json", {"file_sha256": {train.name: sha256(train)}})
            write_json(data / "metadata.json", {"train_sha256": "old"})
            with self.assertRaisesRegex(ValueError, "different train"):
                predict(SimpleNamespace(data=data, model_dir=data, split="test"))
            train.write_text("edited", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "modified"):
                verify_files(data)


class BlindReviewTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)
        self.bench = []
        for i in range(400):
            base = dict(row_id=str(i), group_id=str(i // 2), label="negative", split="validation")
            self.bench.extend([
                dict(base, example_id=f"{i}/clean/0", text=f"Kötü {i}", kind="clean", rate=0, edited_words=0),
                dict(base, example_id=f"{i}/ascii/5", text=f"Kotu {i}", kind="ascii", rate=5, edited_words=1)])
        self.info = write_blind_review(self.data, self.bench, 180, 1729)
        self.key = read_rows(self.data / "review_key.jsonl")
        with (self.data / "review_blind.csv").open(encoding="utf-8", newline="") as stream:
            self.rows = list(csv.DictReader(stream))
        self.file = self.data / "answer.csv"

    def save(self, rows):
        write_csv(self.file, ["text", "label", "notes", "item_id"], rows)

    def test_complete_shuffled_roundtrip_and_uncertainty(self):
        self.assertEqual(self.info["unique_groups"], 180)
        self.assertGreaterEqual(self.info["min_row_distance"], 30)
        self.assertEqual(len({r["text"] for r in self.rows}), 360)
        self.assertEqual(set(self.rows[0]), {"label", "text", "notes", "item_id"})
        answers = {self.key[0]["original_id"]: "positive", self.key[1]["variant_id"]: "uncertain"}
        self.save([dict(r, label=answers.get(r["item_id"], "negative")) for r in reversed(self.rows)])
        write_rows(self.data / "validation.jsonl", self.bench)
        write_json(self.data / "manifest.json", {"file_sha256": {
            name: sha256(self.data / name) for name in ["validation.jsonl", "review_key.jsonl"]}})
        output = self.data / "out"
        score_review(SimpleNamespace(input=self.file, data=self.data, output=output))
        summary = json.loads((output / "audit.json").read_text())
        self.assertEqual(summary["totals"], dict(preserved=178, changed=1, uncertain=1, missing=0))

    def test_bad_or_incomplete_answers_are_rejected(self):
        rows = [dict(r, label="neutral") for r in self.rows]
        for bad in [self.rows, rows[1:], rows + [rows[0]], [dict(rows[0], text="changed")] + rows[1:],
                    [dict(rows[0], item_id="unknown")] + rows[1:], [dict(rows[0], label="ok")] + rows[1:]]:
            self.save(bad)
            with self.assertRaises(ValueError):
                reconcile(self.file, self.key, self.bench)
