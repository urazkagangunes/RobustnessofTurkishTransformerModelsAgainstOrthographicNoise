import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from robustness.bilge import completion_prefix
from robustness.common import BILGE_MODEL, INVALID, LABELS, read_rows, write_rows
from robustness.data import assign_splits, group_rows, load_dataset
from robustness.llm import PROMPT, SCHEMA, classify, parse_label, setup
from robustness.noise import KINDS, RATES, perturb
from robustness.report import statistics


class PipelineTests(unittest.TestCase):
    def test_grouped_split_keeps_exact_near_and_known_family_together(self):
        examples = [
            ("Öğretmen günlük çalışmaları ve hazırlıkları erkenden paylaştı.", "neutral", []),
            ("Ogretmen gunluk calismalari ve hazirliklari erkenden paylasti!", "neutral", []),
            ("Ogretmen gunluk calismalari ve hazirliklari erkenden paylasmis.", "negative", []),
            ("Paket inanılmaz derecede güzel hazırlanmış, teşekkür ederim.", "positive", ["f1"]),
            ("Müthiş ürün.", "positive", ["f1"]),
            ("Arızalandı.", "negative", []),
            ("Beğenmedim.", "negative", []),
            ("Ders notu.", "neutral", []),
            ("Bugün dünün fiyatı geçerli.", "neutral", []),
            ("Emeğe sağlık.", "positive", []),
            ("Harika bir deneyim.", "positive", []),
        ]
        rows = [dict(row_id=str(i), text=text, label=label, families=family)
                for i, (text, label, family) in enumerate(examples)]
        groups = group_rows(rows, 0.8)
        self.assertEqual(rows[0]["group_id"], rows[1]["group_id"])
        self.assertEqual(rows[1]["group_id"], rows[2]["group_id"])
        self.assertEqual(rows[3]["group_id"], rows[4]["group_id"])
        splits, _ = assign_splits(groups, 42)
        memberships = {split: {row["group_id"] for row in data} for split, data in splits.items()}
        self.assertEqual(sum(map(len, memberships.values())), len(set.union(*memberships.values())))

    def test_official_numeric_labels_and_exact_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv = Path(tmp) / "original.csv"
            csv.write_text("Sentence,Label\nKötü,0\nDüz,1\nGüzel,2\nGüzel,2\nAynı,0\nAynı,2\n",
                           encoding="utf-8")
            rows, stats = load_dataset(csv, "zero-based")
            self.assertEqual([row["label"] for row in rows], list(LABELS))
            self.assertEqual(stats["exact_duplicates_removed"], 1)
            self.assertEqual(stats["conflicting_exact_rows_removed"], 2)

    def test_edits_are_reproducible_nested_and_ignore_protected_tokens(self):
        text = "https://örnek.web/#güzel @gözlük #şenlik değil " + " şüpheli gözlük şeker çiçek" * 20
        for kind in KINDS:
            results = [perturb(text, kind, rate, 1729, "doc") for rate in RATES]
            self.assertEqual(results, [perturb(text, kind, rate, 1729, "doc") for rate in RATES])
            counts = [count for _, _, count in results]
            self.assertEqual(counts, sorted(counts))
            for changed, _, _ in results:
                self.assertTrue(changed.startswith("https://örnek.web/#güzel @gözlük #şenlik değil "))

    def test_invalid_responds_as_an_error_instead_of_an_extra_gold_class(self):
        observed = np.array([[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0]])
        macro, accuracy, f1_negative, f1_neutral, f1_positive = statistics(observed)
        self.assertAlmostEqual(macro, (2 / 3 + 1 + 1) / 3)
        self.assertAlmostEqual(accuracy, 3 / 4)
        self.assertAlmostEqual(f1_negative, 2 / 3)
        self.assertEqual((f1_neutral, f1_positive), (1, 1))
        self.assertEqual(parse_label('{"label":"neutral"}'), "neutral")
        self.assertEqual(parse_label('{"label":"neutral","extra":true}'), INVALID)

    def test_bilge_ollama_uses_plain_completion_with_the_shared_schema(self):
        args = SimpleNamespace(system="bilge", model=None, split="validation", seed=42,
                               bilge_ollama=True, ollama_context=1024)
        name = "orthography-bilge-9b:q4_k_m"
        tags = {"models": [{"name": name, "digest": "abc",
                            "details": {"quantization_level": "Q4_K_M"}}]}
        response = {"model": name, "response": '{"label":"neutral"}'}
        with patch("robustness.llm.http_json", side_effect=[tags, {"version": "test"}, response]) as http:
            settings, predict = setup(args, "benchmark")
            result, _ = predict("Duyuru bugün yayımlandı.")
        url, body = http.call_args.args
        self.assertTrue(url.endswith("/api/generate"))
        self.assertTrue(body["raw"])
        self.assertEqual(body["format"], SCHEMA)
        self.assertEqual(body["options"]["num_ctx"], 1024)
        self.assertIn(PROMPT, body["prompt"])
        self.assertEqual(settings["system"], "bilge-gguf")
        self.assertEqual(settings["label_scoring"], "grammar_greedy")
        self.assertEqual(result, "neutral")

    def test_bilge_defaults_to_the_official_checkpoint(self):
        args = SimpleNamespace(system="bilge", model=None, split="test", seed=42, bilge_ollama=False)
        with patch("robustness.bilge.setup_bilge", return_value=("metadata", "predict")) as backend:
            self.assertEqual(setup(args, "benchmark"), ("metadata", "predict"))
        self.assertEqual(backend.call_args.args[1]["model"], BILGE_MODEL)
        prefix = completion_prefix(PROMPT, 'Alıntı: "güzel"')
        self.assertIn('Alıntı', prefix)
        self.assertTrue(prefix.endswith('{"label": "'))

    def test_llm_resume_reuses_identical_inputs_and_exports_only_when_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rows = [
                {"example_id": "1/clean/0", "text": "Güzel"},
                {"example_id": "1/ascii/5", "text": "Güzel"},
                {"example_id": "1/ascii/20", "text": "Guzel"},
            ]
            write_rows(folder / "validation.jsonl", rows)
            output = folder / "predictions.jsonl"
            args = SimpleNamespace(data=folder, split="validation", output=output, limit=1, system="fake")
            calls = []

            def fake_predict(text):
                calls.append(text)
                return "positive", {"model": "fake"}

            def fake_setup(_args, sha):
                return dict(provider="ollama", benchmark_sha256=sha), fake_predict

            with patch("robustness.llm.setup", side_effect=fake_setup):
                classify(args)
                self.assertFalse(output.exists())
                classify(args)
                classify(args)

            self.assertEqual(calls, ["Güzel", "Guzel"])
            self.assertEqual(len(read_rows(output)), 3)
            sidecar = json.loads(output.with_suffix(".meta.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar["requests"], 2)
            with closing(sqlite3.connect(output.with_suffix(".sqlite3"))) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0], 2)


if __name__ == "__main__":
    unittest.main()

