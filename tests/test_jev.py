import csv
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import httpx

from robustness.__main__ import parser
from robustness.common import INVALID, LABELS, read_rows, write_rows
from robustness.llm import JevPredictor, classify, setup
from robustness.noise import CONDITIONS, variants
from robustness.report import report
from scripts.check_jev import PILOT_QUESTION, probe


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
        # Capture fully built requests. Never let a unit test connect to OpenCode.
        sender = patch("httpx.Client.send", return_value=httpx.Response(200, json=answer()))
        self.send = sender.start()
        self.addCleanup(sender.stop)

    def predictor(self):
        meta, predict = setup(self.args, "benchmark")
        self.addCleanup(predict.close)
        return meta, predict

    def test_api_wire_format_and_decision_metadata(self):
        text = 'Hızlı kargo, çok sevindim! "Örnek"'
        meta, predict = self.predictor()
        label, raw = predict(text)
        request = self.send.call_args.args[0]
        self.assertEqual(str(request.url), "https://opencode.ai/inference/systemone/v1/systemone")
        self.assertNotIn("Authorization", request.headers)
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.headers["User-Agent"], "python-httpx/" + httpx.__version__)
        self.assertEqual(request.headers["Content-Type"], "application/json")
        self.assertIn(text.split(",")[0].encode(), request.content)
        body = json.loads(request.content)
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
        with patch.dict(os.environ, {}, clear=True):
            meta, _ = self.predictor()
            self.assertEqual(meta["authentication"], "anonymous")
            self.assertTrue(meta["free_only"])
            for model in ("jev-1.16.0", "jev-latest", "jev-1.13"):
                self.args.model = model
                with self.assertRaisesRegex(ValueError, "Only the free"):
                    setup(self.args, "hash")
            self.send.assert_not_called()

    def test_opencode_key_authenticates_the_same_free_model(self):
        with patch.dict(os.environ, {"OPENCODE_API_KEY": "test-only-opencode"}):
            meta, predict = self.predictor()
            label, raw = predict("Gayet iyi")
        request = self.send.call_args.args[0]
        self.assertEqual(request.headers["Authorization"], "Bearer test-only-opencode")
        self.assertEqual(json.loads(request.content)["model"], "jev-1.13-free")
        self.assertEqual(meta["authentication"], "opencode_key")
        self.assertNotIn("test-only-opencode", json.dumps([meta, raw]))
        self.assertEqual(label, "positive")

    def test_invalid_label_incomplete_response_and_wrong_version(self):
        _, predict = self.predictor()
        broken = answer()
        broken["answers"]["sentiment"]["confidence"] = 1.4
        with patch.object(JevPredictor, "_post", side_effect=[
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
        classify(self.args)
        for usage in [None, {}, {"cost": 0}, {"cost": 0, "opencode": {"billing_source": "paid"}},
                      *[dict(answer()["usage"], cost=v) for v in (False, "0", None, 0.005)]]:
            with self.subTest(usage=usage), patch.object(JevPredictor, "_post",
                                                        return_value=dict(answer(), usage=usage)) as api:
                with self.assertRaisesRegex(RuntimeError, "billing_source=free"):
                    classify(self.args)
                api.assert_called_once()
        self.assertFalse(self.out.exists())
        with closing(sqlite3.connect(self.out.with_suffix(".sqlite3"))) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0], 1)

    def test_retry_uses_same_free_request_and_honors_retry_after(self):
        _, predict = self.predictor()
        with patch("robustness.llm.time.sleep") as sleep:
            self.send.side_effect = [httpx.Response(529, headers={"Retry-After": "4"}),
                                     httpx.Response(200, json=answer())]
            self.assertEqual(predict("Gayet iyi")[0], "positive")
            first, second = (call.args[0] for call in self.send.call_args_list)
            self.assertEqual(first.content, second.content)
            self.assertEqual(first.url, second.url)
            sleep.assert_called_once_with(4)

    def test_reference_probe_uses_only_the_old_pilot_question(self):
        result = probe(reference=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["question"], "trsav1_pilot")
        self.assertEqual(result["billing_source"], "free")
        self.assertEqual(result["cost"], 0)
        self.send.assert_called_once()
        request = self.send.call_args.args[0]
        self.assertNotIn("Authorization", request.headers)
        self.assertEqual(json.loads(request.content)["questions"], {"sentiment": PILOT_QUESTION})
        self.assertEqual(tuple(PILOT_QUESTION["criteria"]), ("positive", "negative", "neutral"))
        self.assertTrue(probe()["ok"])
        self.assertNotEqual(json.loads(self.send.call_args.args[0].content)["questions"]["sentiment"],
                            PILOT_QUESTION)

    def test_access_denial_does_not_retry_or_log_response(self):
        self.send.return_value = httpx.Response(403, text="sensitive-body")
        result = probe(reference=True)
        self.assertFalse(result["ok"])
        self.assertEqual(result["http_status"], 403)
        self.assertIsNone(result["winerror"])
        self.assertNotIn("sensitive-body", json.dumps(result))
        self.send.assert_called_once()

    def test_windows_denial_distinct_from_remote_denial(self):
        denied = PermissionError()
        denied.winerror = 10013
        error = httpx.ConnectError("connection blocked")
        error.__cause__ = denied
        self.send.side_effect = error
        result = probe(reference=True)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["http_status"])
        self.assertEqual(result["winerror"], 10013)
        self.send.assert_called_once()

    def test_resume_and_evaluate_all_noise_conditions(self):
        base = [dict(row_id=str(i), group_id=str(i), text=t, label=LABELS[i]) for i, t in enumerate(
            ["Berbat bir ürün, üzüldüm.", "Bugün cuma günü.", "Harika bir deneyim, teşekkürler."])]
        rows = list(variants(base, "validation", 1729))
        write_rows(self.data / "validation.jsonl", rows)
        self.args.limit = 1
        classify(self.args)
        self.assertFalse(self.out.exists())
        self.args.limit = None
        classify(self.args)
        self.assertEqual(self.send.call_count, len({r["text"] for r in rows}))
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
