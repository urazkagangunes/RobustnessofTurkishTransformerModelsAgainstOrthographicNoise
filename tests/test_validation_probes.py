from pathlib import Path
import tempfile
import unittest

import numpy as np

from robustness import tweet
from robustness.__main__ import parser
from robustness.common import sha256, write_json, write_rows
from robustness.noise import KINDS
from scripts.run_transfer import verify_run
from scripts.score_probes import breakdown, load_predictions, paired_interval, robust_metrics
from scripts.validation_probes import repair_summary


class TweetTests(unittest.TestCase):
    def test_tweet_cli_and_normalization(self):
        args = parser().parse_args("train --data data --output out --encoder turkishbertweet --regime clean".split())
        inputs = ["IĞDIR, İZMİR! @Kişi #ÇokGüzel ☀", "ÇOOK ıyı"]
        self.assertEqual(tweet.model_inputs(inputs, args.encoder),
                         ["ığdır, izmir! @kişi #çokgüzel ☀", "çook ıyı"])
        self.assertEqual(tweet.model_inputs(inputs, "berturk"), inputs)
        self.assertEqual(tweet.model_inputs(inputs, "electra"), inputs)
        self.assertEqual(tweet.MAX_LENGTH, 128)

    def test_wrong_snapshot_and_relabelled_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root / "source.json", dict(repo=tweet.REPO, revision="main", files={}))
            with self.assertRaises(ValueError):
                tweet.verify_base(root)
            write_json(root / "source.json", dict(repo=tweet.REPO, revision=tweet.REVISION,
                                                  files={name: "bad" for name in tweet.FILES}))
            with self.assertRaisesRegex(ValueError, "base weights"):
                tweet.verify_base(root)
            for p in ("train.jsonl", "validation_clean.jsonl"):
                (root / p).write_text("row", encoding="utf-8")
            write_json(root / "metadata.json", dict(encoder="berturk", max_length=256))
            from unittest.mock import patch
            with patch.object(tweet, "verify_base", return_value="ok"):
                with self.assertRaisesRegex(ValueError, "Different settings"):
                    verify_run(root, tweet.NAME, "clean", 42, root, root)


class ProbeTests(unittest.TestCase):
    def test_correctness_is_distinct_from_invariance(self):
        p = np.array([[0, 0, 0, 0, 0], [1, 1, 0, 2, 1], [1, 1, 1, 1, 1]])
        y = np.array([0, 1, 2])
        stats = robust_metrics(y, p)
        self.assertAlmostEqual(stats["all_correct"], 1/3)
        self.assertAlmostEqual(stats["original_accuracy"], 2/3)
        self.assertEqual(stats["lost"], 1)
        self.assertEqual(stats["loss_given_correct"], .5)
        self.assertAlmostEqual(stats["any_flip"], 1/3)
        self.assertIsNone(robust_metrics(y[2:], p[2:])["loss_given_correct"])

    def test_repair_distinguishes_wrong_change_from_abstention(self):
        rows = [dict(words=[w] + [a]*4, texts=["X "+w] + ["X "+a]*4)
                for w, a in [("çok", "cok"), ("iş", "is"), ("gül", "gul")]]
        def change(s):
            return s.replace("cok", "çok").replace("is", "iz")
        metrics = repair_summary(rows, change)
        self.assertEqual(len(metrics), 4)
        self.assertEqual((metrics[0]["attempts"], metrics[0]["recovered"],
                          metrics[0]["wrong_change"], metrics[0]["sentence_recovered"]), (2, 1, 1, 1))
        self.assertEqual(metrics[0]["precision"], .5)
        self.assertIsNone(repair_summary(rows, lambda s: s)[0]["precision"])

    def test_bins_exclude_unseen_edits_and_truncation(self):
        features = dict(known=np.ones((3, 5), dtype=bool), unclipped=np.array([True, True, False]),
                        berturk=np.array([[2, 3, 4, 5, 6]] * 3),
                        berturk_invisible=np.array([[False]*4, [True]*4, [False]*4]))
        y = np.array([1, 1, 0])
        p = np.array([[1, 0, 1, 1, 1], [1, 1, 1, 1, 1], [0, 0, 0, 0, 0]])
        summary = list(breakdown(y, p, features, "berturk"))
        a = {r["category"]: r for r in summary if r["kind"] == "ascii"}
        self.assertEqual(a["longer"]["n"], 1)
        self.assertEqual(a["longer"]["harm_rate"], 1)
        self.assertEqual(a["recognized"]["n"], 3)

    def test_paired_interval_keeps_groups(self):
        r = paired_interval(np.array([1, -1, 0]), ["a", "a", "b"], 50)
        self.assertEqual((r["groups"], r["delta"], r["ci_low"], r["ci_high"]), (2, 0, 0, 0))
        with self.assertRaises(ValueError):
            paired_interval(np.array([1]), [], 5)

    def test_prediction_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "berturk-42"
            meta_path = path / "A.meta.json"
            data = path / "A.jsonl"
            rows = [dict(row_id="x", group="g", truth=2)]
            scores = [dict(**rows[0], panel="matched/" + kind, base=2, pred=1) for kind in KINDS]
            def save(split="validation"):
                write_rows(data, scores)
                write_json(meta_path, dict(encoder="berturk", seed=42, arm="A", bundle="f",
                                           split=split, predictions_sha256=sha256(data)))
            save()
            self.assertEqual(load_predictions(meta_path, rows, "f")[1].tolist(), [[2, 1, 1, 1, 1]])
            save("test")
            with self.assertRaisesRegex(ValueError, "split"):
                load_predictions(meta_path, rows, "f")
            save()
            data.write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Modified"):
                load_predictions(meta_path, rows, "f")
            scores[0]["base"] = 0
            save()
            with self.assertRaisesRegex(ValueError, "Inconsistent"):
                load_predictions(meta_path, rows, "f")
            scores[0]["base"] = 2
            scores.pop()
            save()
            with self.assertRaisesRegex(ValueError, "Unpaired"):
                load_predictions(meta_path, rows, "f")
