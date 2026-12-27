"""Offline checks for the shared comparison, resumption, and anonymous access."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sqlite3
import unittest
from unittest.mock import patch

from phase4 import jev, status
from phase4.compare import metrics, compute, copy_checked, check_holm
from robustness.common import LABELS, INVALID, write_json, write_rows
from robustness.noise import CONDITIONS


class Limits(unittest.TestCase):
    def test_pause_until_next_local_day(self):
        state = {"status": "rate_limited", "date": "2026-12-23"}
        self.assertTrue(jev.paused(state, "2026-12-23"))
        self.assertFalse(jev.paused(state, "2026-12-24"))
        self.assertFalse(jev.paused({"status": "connection_error"}, "2026-12-23"))
        self.assertFalse(jev.paused({}, "2026-12-23"))

    def test_no_request_or_cache_update_after_limit(self):
        with TemporaryDirectory() as tmp, patch.object(jev, "ART", Path(tmp)), \
                patch.object(jev, "STATE", Path(tmp)/"state.json"), \
                patch.object(jev, "count", return_value=129), patch.object(jev, "run") as run, \
                patch("builtins.print"):
            jev.record("rate_limited", 429)
            jev.execute()
            run.assert_not_called()
            record = status.load(jev.STATE)
            self.assertEqual((record["completed"], record["remaining"]), (129, 2151))
            self.assertEqual(status.load(jev.ART/"jev_events.jsonl"), record)

    def test_manual_retry_tied_to_one_event(self):
        today = "2026-12-25"
        stamp = today+"T12:56:00+03:00"
        state = dict(timestamp=stamp, date=today, status="rate_limited", http_status=429,
                     benchmark=jev.TARGET)
        self.assertFalse(jev.manual_request(state, today, None))
        self.assertTrue(jev.manual_request(state, today, stamp))
        self.assertRaises(ValueError, jev.manual_request, state, "2026-12-26", stamp)
        for change in ({"timestamp":today+"T13:30:00+03:00"}, {"status":"manual_resume"},
                       {"http_status":500}, {"benchmark":"other"}):
            self.assertRaises(ValueError, jev.manual_request, dict(state,**change), today, stamp)

    def test_free_response_required(self):
        pin = {"response_model": "jev-1.13-free"}
        for amount, source in [(0, "free"), (1, "free"), (False, "free"), (0, "paid")]:
            usage = dict(cost=amount, opencode=dict(billing_source=source))
            raw = dict(model=pin["response_model"], choice="neutral", usage=usage)
            if source == "free" and type(amount) is int and amount == 0:
                self.assertEqual(status.validate_response("jev", pin, raw, "neutral"), usage)
            else:
                self.assertRaises(ValueError, status.validate_response, "jev", pin, raw, "neutral")


class Coverage(unittest.TestCase):
    def test_missing_service_remains_in_holm_family(self):
        pairs = [dict(p=.02, p_holm=.14), dict(p=.01, p_holm=.08),
                 dict(p=.021, p_holm=.14)] + [dict(p=.4,p_holm=1.)]*4
        check_holm(pairs)
        pairs[1]["p_holm"] = .07
        self.assertRaises(ValueError, check_holm, pairs)

    def test_partial_cache_invalid_and_drift(self):
        pin = status.load(jev.PROJECT/status.SETTINGS)["llama"]
        config = dict(pin, benchmark_sha256=jev.TARGET, split="test")
        config.pop("response_model")
        raw = dict(model=pin["response_model"], content="{}", done_reason="length")
        rows = [{"text": "test"}]*2 + [{"text": "unseen"}]
        with TemporaryDirectory() as tmp, patch.object(status, "PRED", Path(tmp)):
            with closing(sqlite3.connect(Path(tmp)/"llama.sqlite3")) as db:
                db.execute("CREATE TABLE settings(metadata)")
                db.execute("CREATE TABLE predictions(text PRIMARY KEY,label,raw)")
                db.execute("INSERT INTO settings VALUES(?)", (json.dumps(config),))
                db.execute("INSERT INTO predictions VALUES(?,?,?)", ("test", INVALID, json.dumps(raw)))
                db.commit()
                s = status.inspect("llama", rows)
                self.assertFalse(s["finished"])
                self.assertEqual((s["completed"], s["invalid_distinct"], s["invalid_rows"],
                                  s["stopped_at_limit"]), (1, 1, 2, 1))
                self.assertRaises(ValueError, status.inspect, "llama", [{"text":"unseen"}])
                db.execute("UPDATE settings SET metadata=?", (json.dumps(dict(config, seed=44)),))
                db.commit()
                self.assertRaises(ValueError, status.inspect, "llama", rows)

    def test_invalid_is_a_miss(self):
        self.assertEqual(metrics(LABELS, [*LABELS[:2], INVALID]), (2/3, 2/3))
        self.assertRaises(ValueError, metrics, LABELS, ["neutral"])
        self.assertRaises(ValueError, metrics, LABELS, ["other"]*3)

    def test_pairing_and_duplicate_inputs(self):
        rows = [dict(row_id=i, example_id=f"{i}-{k}-{v}", text=str(i), kind=k,
                     rate=v, label=LABELS[i%3]) for i in range(300) for k,v in CONDITIONS]
        preds = [dict(example_id=r["example_id"], prediction=r["label"]) for r in rows]
        with TemporaryDirectory() as tmp:
            f = Path(tmp)/"mock.jsonl"
            write_json(f.with_suffix(".meta.json"), dict(system="mock", split="test",
                       seed=42, benchmark_sha256=jev.TARGET))
            write_rows(f, reversed(preds))
            totals, records = compute(rows, [f])
            self.assertEqual(len(totals), 13)
            self.assertTrue(all(r["f1"] == 1 and r["changed"] == 0 for r in records))
            preds[1]["prediction"] = INVALID
            write_rows(f, preds)
            self.assertRaises(ValueError, compute, rows, [f])
            rows[1]["text"] = "altered"
            _, records = compute(rows, [f])
            self.assertEqual(sum(r["changed"] for r in records), 1)
            self.assertEqual(sum(r["invalid"] for r in records), 1)
            write_rows(f, preds[:-1]+preds[:1])
            self.assertRaises(ValueError, compute, rows, [f])

    def test_do_not_overwrite_different_inputs(self):
        with TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/"a", Path(tmp)/"b"
            src.write_bytes(b"one")
            copy_checked(src, dst)
            src.write_bytes(b"two")
            self.assertRaises(ValueError, copy_checked, src, dst)
            self.assertEqual(dst.read_bytes(), b"one")
