import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from robustness.common import LABELS, read_rows, write_rows
from robustness.llm import PROMPT, SCHEMA, classify, setup
from robustness.noise import CONDITIONS
from scripts.llm_pilot import scores, select


class PilotTests(unittest.TestCase):
    def test_gpt_oss_uses_local_chat_and_only_the_final_label(self):
        args = SimpleNamespace(system="gpt-oss", model=None, split="validation", seed=42,
                               ollama_context=1024)
        tags = {"models": [{"name": "gpt-oss:20b", "digest": "local-model-id",
                            "details": {"quantization_level": "MXFP4"}}]}
        response = {"model": "gpt-oss:20b", "done_reason": "stop",
                    "message": {"content": '{"label":"positive"}', "thinking": "unused"}}
        with patch("robustness.llm.http_json", side_effect=[tags, {"version": "test"}, response]) as http:
            meta, predict = setup(args, "hash")
            label, raw = predict("Ürünü beğendim.")
        self.assertEqual(meta["provider"], "ollama")
        self.assertEqual(meta["system"], "gpt-oss")
        self.assertEqual(meta["digest"], "local-model-id")
        self.assertEqual(meta["thinking"], "low")
        self.assertEqual(label, "positive")
        self.assertNotIn("thinking", raw)
        self.assertTrue(all(call.kwargs["local"] for call in http.call_args_list))
        url, body = http.call_args.args
        self.assertEqual(url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(body["model"], "gpt-oss:20b")
        self.assertEqual(body["format"], SCHEMA)
        self.assertEqual(body["think"], "low")
        self.assertEqual(body["options"], {"num_ctx": 1024, "temperature": 0, "num_predict": 768, "seed": 42})
        self.assertEqual(body["messages"], [{"role": "system", "content": PROMPT},
                                           {"role": "user", "content": "Ürünü beğendim."}])

    def test_gpt_oss_never_falls_back_to_cloud_or_another_model(self):
        args = SimpleNamespace(system="gpt-oss", model="gpt-oss:20b-cloud", split="validation", seed=42)
        with patch("robustness.llm.http_json") as http:
            with self.assertRaisesRegex(ValueError, "local GPT-OSS"):
                setup(args, "hash")
            http.assert_not_called()
            args.model = None
            http.return_value = {"models": []}
            with self.assertRaisesRegex(ValueError, "ollama pull gpt-oss:20b"):
                setup(args, "hash")
            http.return_value = {"models": [{"name": "gpt-oss:20b", "remote_host": "cloud"}]}
            with self.assertRaisesRegex(ValueError, "locally installed"):
                setup(args, "hash")
            self.assertEqual(http.call_count, 2)

    def sample(self):
        rows = []
        for i in range(6):
            text = "Bir metnin farklı biçimlerini deniyoruz, örnek " + chr(65 + i)
            for kind, rate in CONDITIONS:
                changed = rate >= 10
                rows.append(dict(split="validation", row_id=str(i), group_id=str(i), label=LABELS[i % 3],
                                 kind=kind, rate=rate, example_id=f"{i}/{kind}/{rate}",
                                 edited_words=int(changed), text=text + (kind if changed else "")))
        return rows

    def test_balanced_selection_is_stable_and_validation_only(self):
        rows = self.sample()
        self.assertEqual(select(reversed(rows)), rows)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            select(rows[:-1])
        rows[0]["split"] = "test"
        with self.assertRaisesRegex(ValueError, "validation"):
            select(rows)

    def test_reject_repeated_groups_and_noop_high_rate(self):
        rows = self.sample()
        for row in rows:
            if row["row_id"] == "1":
                row["group_id"] = "0"
        with self.assertRaisesRegex(ValueError, "independent"):
            select(rows)
        rows = self.sample()
        rows[3]["text"] = rows[0]["text"]
        with self.assertRaisesRegex(ValueError, "independent"):
            select(rows)

    def test_distinguishes_conditions_from_unique_inputs(self):
        rows = self.sample()
        predictions = {r["example_id"]: r["label"] for r in rows}
        predictions["0/ascii/10"] = predictions["0/ascii/20"] = "positive"
        results = scores(rows, predictions)
        self.assertEqual(results["clean_correct"], 6)
        self.assertEqual(results["edited_flips"], 2)
        self.assertEqual(results["unique_edited_flips"], 1)
        self.assertEqual(results["unique_changes_by_kind"], {"ascii": {"lost": 1}})
        self.assertEqual(results["edited_correct"], 46)
        self.assertEqual(results["unique_edited_correct"], 23)

    def test_local_queue_deduplicates_and_resumes_without_changing_row_order(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            rows = self.sample()
            write_rows(data / "validation.jsonl", rows)
            args = SimpleNamespace(system="llama", split="validation", data=data,
                                   output=data / "llama.jsonl", limit=3)
            with patch("robustness.llm.setup") as setup:
                predict = setup.return_value.predict
                predict.return_value = ("neutral", {"model": "mock"})
                setup.return_value = ({"provider": "ollama"}, predict)
                classify(args, ollama_workers=3)
                self.assertFalse(args.output.exists())
                self.assertEqual(predict.call_count, 3)
                args.limit = None
                classify(args, ollama_workers=3)
                self.assertEqual(predict.call_count, len({r["text"] for r in rows}))
                self.assertEqual([r["example_id"] for r in read_rows(args.output)],
                                 [r["example_id"] for r in rows])

    def test_remote_provider_cannot_use_the_local_queue(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            write_rows(data / "validation.jsonl", self.sample())
            args = SimpleNamespace(system="jev", split="validation", data=data,
                                   output=data / "jev.jsonl", limit=3)
            with patch("robustness.llm.setup") as setup:
                predict = setup.return_value.predict
                setup.return_value = ({"provider": "opencode"}, predict)
                with self.assertRaisesRegex(ValueError, "local Ollama"):
                    classify(args, ollama_workers=3)
                predict.assert_not_called()
