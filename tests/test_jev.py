import csv
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from robustness.__main__ import parser
from robustness.common import INVALID, LABELS, read_rows, write_rows
from robustness.llm import classify, setup
from robustness.noise import CONDITIONS, variants
from robustness.report import report


def answer(choice="positive", model="jev-1.13-free"):
    return {
        "model": model,
        "answers": {"sentiment": {
            "type": "choice", "choice": choice, "confidence": 0.83,
            "probabilities": {"negative": 0.03, "neutral": 0.05, "positive": 0.92},
        }},
        "usage": {"input_tokens": 112, "output_tokens": 9, "cost": 0,
                  "opencode": {"billing_source": "free"}},
    }


class JevTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)
        self.out = self.data / "jev.jsonl"
        self.args = parser().parse_args(["llm", "--system", "jev", "--data", folder.name,
                                         "--output", str(self.out)])
        self.env = patch.dict(os.environ, {"TYPESAFE_API_KEY": "test-only-key",
                                           "OPENCODE_API_KEY": ""})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_api_wire_format_and_decision_metadata(self):
        text = 'Hızlı kargo, çok sevindim! "Örnek"'
        with patch("robustness.llm.build_opener") as opener:
            transport = opener.return_value.open
            transport.return_value = BytesIO(json.dumps(answer()).encode())
            meta, predict = setup(self.args, "benchmark")
            label, raw = predict(text)
        request = transport.call_args.args[0]
        self.assertEqual(request.full_url, "https://opencode.ai/inference/systemone/v1/systemone")
        self.assertFalse(request.has_header("Authorization"))
        self.assertEqual(request.get_method(), "POST")
        body = json.loads(request.data)
        self.assertEqual(body, {"model": "jev-1.13-free", "state": text, "questions": meta["schema"]})
        question = body["questions"]["sentiment"]
        self.assertEqual(question["type"], "choice")
        self.assertEqual(tuple(question["criteria"]), LABELS)
        self.assertNotIn("JSON", question["instructions"])
        self.assertEqual(label, "positive")
        self.assertEqual(raw["confidence"], 0.83)
        self.assertEqual(raw["probabilities"]["positive"], 0.92)
        self.assertNotIn("test-only-key", json.dumps([body, meta, raw]))

    def test_no_keys_needed_and_paid_overrides_blocked_before_request(self):
        with patch.dict(os.environ, {}, clear=True), patch("robustness.llm.http_json") as api:
            meta, _ = setup(self.args, "hash")
            self.assertEqual(meta["authentication"], "anonymous")
            self.assertTrue(meta["free_only"])
            for model in ("jev-1.16.0", "jev-latest", "jev-1.13"):
                self.args.model = model
                with self.assertRaisesRegex(ValueError, "Only the free"):
                    setup(self.args, "hash")
            api.assert_not_called()

    def test_opencode_key_authenticates_the_same_free_model(self):
        with patch.dict(os.environ, {"OPENCODE_API_KEY": "test-only-opencode"}), \
                patch("robustness.llm.build_opener") as opener:
            transport = opener.return_value.open
            transport.return_value = BytesIO(json.dumps(answer()).encode())
            meta, predict = setup(self.args, "hash")
            label, raw = predict("Gayet iyi")
        request = transport.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer test-only-opencode")
        self.assertEqual(json.loads(request.data)["model"], "jev-1.13-free")
        self.assertEqual(meta["authentication"], "opencode_key")
        self.assertNotIn("test-only-opencode", json.dumps([meta, raw]))
        self.assertEqual(label, "positive")

    def test_invalid_label_incomplete_response_and_wrong_version(self):
        _, predict = setup(self.args, "hash")
        broken = answer()
        broken["answers"]["sentiment"]["confidence"] = 1.4
        with patch("robustness.llm.http_json", side_effect=[
                answer("unknown"), dict(answer(), answers={}), answer(model="jev-1.14.0"), broken]):
            self.assertEqual(predict("Örnek")[0], INVALID)
            with self.assertRaisesRegex(RuntimeError, "choice"):
                predict("Örnek")
            with self.assertRaisesRegex(RuntimeError, "did not return"):
                predict("Örnek")
            with self.assertRaisesRegex(RuntimeError, "probabilities"):
                predict("Örnek")

    def test_unconfirmed_billing_cannot_pollute_cache(self):
        self.args.limit = 1
        write_rows(self.data / "validation.jsonl", [{"example_id": str(i), "text": t}
                                                   for i, t in enumerate(["İyi", "Kötü"])])
        with patch("robustness.llm.http_json", return_value=answer()):
            classify(self.args)
        for usage in [None, {}, {"cost": 0}, {"cost": 0, "opencode": {"billing_source": "paid"}},
                      *[dict(answer()["usage"], cost=v) for v in (False, "0", None, 0.005)]]:
            with self.subTest(usage=usage), patch("robustness.llm.http_json",
                                                  return_value=dict(answer(), usage=usage)) as api:
                with self.assertRaisesRegex(RuntimeError, "billing_source=free"):
                    classify(self.args)
                api.assert_called_once()
        self.assertFalse(self.out.exists())
        with closing(sqlite3.connect(self.out.with_suffix(".sqlite3"))) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0], 1)

    def test_retry_uses_same_free_request_and_honors_retry_after(self):
        _, predict = setup(self.args, "hash")
        with patch("robustness.llm.build_opener") as opener, patch("robustness.llm.time.sleep") as sleep:
            transport = opener.return_value.open
            transport.side_effect = [HTTPError("url", 529, "busy", {"Retry-After": "4"}, None),
                                     BytesIO(json.dumps(answer()).encode())]
            self.assertEqual(predict("Gayet iyi")[0], "positive")
            self.assertEqual(transport.call_args_list[0], transport.call_args_list[1])
            sleep.assert_called_once_with(4)

    def test_resume_and_evaluate_all_noise_conditions(self):
        base = [dict(row_id=str(i), group_id=str(i), text=t, label=LABELS[i]) for i, t in enumerate(
            ["Berbat bir ürün, üzüldüm.", "Bugün cuma günü.", "Harika bir deneyim, teşekkürler."])]
        rows = list(variants(base, "validation", 1729))
        write_rows(self.data / "validation.jsonl", rows)
        self.args.limit = 1
        with patch("robustness.llm.http_json", return_value=answer()) as api:
            classify(self.args)
            self.assertFalse(self.out.exists())
            self.args.limit = None
            classify(self.args)
            self.assertEqual(api.call_count, len({r["text"] for r in rows}))
        self.assertEqual(len(read_rows(self.out)), 3 * len(CONDITIONS))
        meta = json.loads(self.out.with_suffix(".meta.json").read_text())
        self.assertEqual(meta["response_model"], "jev-1.13-free")
        self.assertEqual(meta["provider"], "opencode")
        self.assertNotIn(b"test-only-key", self.out.with_suffix(".sqlite3").read_bytes())
        args = parser().parse_args(["report", "--data", str(self.data), "--predictions", str(self.out),
                                    "--output", str(self.data / "report"), "--skip-plot", "--bootstrap", "5"])
        report(args)
        with (args.output / "metrics.csv").open(encoding="utf-8", newline="") as stream:
            metrics = list(csv.DictReader(stream))
        self.assertEqual({(r["kind"], int(r["rate"])) for r in metrics}, set(CONDITIONS))
        self.assertTrue(all(r["system"] == "jev" for r in metrics))
