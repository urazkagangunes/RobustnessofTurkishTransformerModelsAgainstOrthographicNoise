import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from robustness.common import LABELS
from robustness.noise import CONDITIONS
from scripts.phase2_analysis import describe, family_mask, review_scores, reviewed_subsets
from scripts.phase2_lock import compare, verify
from scripts.phase2_benchmark import common_sample, families, heldout_cells, llm, run
from scripts.phase2_panel import check_edits, edit_type, select_main
from scripts.phase2_review import prepare_forms, reconcile, review_packet
from scripts.phase2_stats import group_counts, holm, paired, required_n


def fixture():
    return [dict(row_id=f"r{i}", group_id=f"g{i}", kind=k, rate=v, split="validation",
                 label=LABELS[i%3], text="Bu işlem çok güzel.", example_id=f"r{i}/{k}/{v}")
            for i in range(9) for k,v in CONDITIONS]


class ProtocolTests(unittest.TestCase):
    def test_lock_checks_new_and_modified_files(self):
        snapshot = dict(files={"model":"a"}, environment={"numpy":"pinned"})
        compare(snapshot, dict(snapshot))
        for change in ({"files": {}}, {"files":{"model":"b"}}, {"environment":{}}):
            with self.assertRaisesRegex(ValueError,"Freeze mismatch"):
                compare(snapshot, dict(snapshot, **change))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"lock.json"
            with patch("scripts.phase2_lock.LOCK",path), patch("scripts.phase2_lock.snapshot") as build:
                with self.assertRaisesRegex(ValueError, "Missing"):
                    verify()
                build.return_value = dict(snapshot, weights={})
                verify(create=True)
                build.return_value = dict(snapshot, weights={"x":"y"})
                with self.assertRaisesRegex(ValueError,"Freeze mismatch"):
                    verify(create=True)
                self.assertEqual(json.loads(path.read_text())["weights"], {})

    @patch("scripts.phase2_analysis.untruncated",return_value={"a","b"})
    def test_whole_family_excluded_when_one_variant_truncated(self, unused):
        mask = family_mask([["a","b"],["b","too long"],["a","a"]])
        self.assertEqual(mask.tolist(),[True, False, True])

    def test_difference_in_differences(self):
        y=np.tile(np.arange(3),3)
        labels=np.stack([y,y],axis=1)[:,None,:]
        a=group_counts(y,np.arange(9),labels)
        labels[:,:,1]=(labels[:,:,1]+1)%3
        b=group_counts(y,np.arange(9),labels)
        self.assertEqual(paired(a,b,50,adjust_for_base=True)["delta"],1.)
        self.assertAlmostEqual(paired(a,b,50)["delta"],.5)
        with self.assertRaises(ValueError):
            paired(a[:,:,:1],b[:,:,:1],50,adjust_for_base=True)

    def test_human_reference_never_changes_primary(self):
        from robustness.common import write_rows, write_json, sha256
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            audit=[dict(role="main",row_id=str(i)) for i in range(4)]
            decisions=[dict(r,consensus=LABELS[(i+1)%3], eligible=i!=3) for i,r in enumerate(audit)]
            write_rows(root/"audit.jsonl",audit)
            write_rows(root/"decisions.jsonl",decisions)
            write_json(root/"summary.json",dict(reviewers=2, inputs=["x","y"],
                       panel_sha256=sha256(root/"audit.jsonl"), decisions_sha256=sha256(root/"decisions.jsonl")))
            main="external/main"
            expected={main:[(str(i),str(i),i%3) for i in range(4)],"external/diagnostic":[]}
            with patch("scripts.phase2_panel.checked_rows",return_value=audit):
                subsets=reviewed_subsets(root,root,expected)
            v={main:np.array([0,1,2,0])[:,None,None]*np.ones((4,3,2),dtype=int)}
            results=list(review_scores("model","A",subsets,expected,v))
            self.assertEqual((results[0]["eligible"],results[0]["excluded"]),(3,1))
            self.assertEqual((results[0]["raw_f1"],results[1]["raw_f1"]),(0,1))
            self.assertIsNone(results[-1]["raw_f1"])
            self.assertEqual(len(expected[main]),4)
            write_rows(root/"decisions.jsonl",decisions[:-1])
            with self.assertRaises(ValueError):
                reviewed_subsets(root,root,expected)

    def test_common_grid(self):
        rows = fixture()
        subset = common_sample(rows, "validation", 2)
        self.assertEqual(subset, common_sample(rows, "validation", 2))
        self.assertEqual(len(subset), 78)
        self.assertEqual(len({r["group_id"] for r in subset}), 6)
        for bad in (rows[:-1], rows+rows[:1], [dict(rows[0], group_id="bad")]+rows[1:]):
            with self.assertRaises(ValueError):
                families(bad, "validation")
        with self.assertRaises(ValueError):
            common_sample(rows, "test", 1)
        with self.assertRaises(ValueError):
            common_sample([dict(r, text="a@b") for r in rows], "validation", 1)

    def test_no_heldout_or_network_by_default(self):
        from types import SimpleNamespace
        for split in ("test", "external"):
            with self.assertRaisesRegex(ValueError, "disabled"):
                run(SimpleNamespace(split=split, release=False))
        with self.assertRaisesRegex(ValueError, "transmission"):
            llm("jev", Path("unused"), "validation", False, 1)

    @patch("scripts.phase2_benchmark.analyze", return_value=({},set()))
    def test_unseen_cells(self, unused):
        rows = fixture()
        rows[1]["text"] = "Bu islem cok guzel."
        cells = heldout_cells(rows, "validation", None)
        self.assertEqual(len(cells["original"]), 9)
        self.assertEqual(len(cells["changed/ascii-05"]), 1)
        self.assertEqual(len([name for name in cells if name.startswith("grid/")]), 12)

    def test_adjustment(self):
        np.testing.assert_allclose(holm([.04, .001, .03, .01]), [.06, .004, .06, .03])
        for bad in ([], [-.1], [np.nan], [1.1]):
            with self.assertRaises(ValueError):
                holm(bad)

    def test_same_groups_remain_paired(self):
        y = np.array([0,1,2,0,1,2])
        g = ["a"]*3 + ["b"]*3
        p = np.tile(y[:,None,None], (1,3,2))
        a = group_counts(y, g, p)
        b = group_counts(y, g, (p+1)%3)
        self.assertEqual(a.shape,(2,3,2,3,4))
        tied = paired(a, a, 100)
        self.assertEqual((tied["p"], tied["delta"], tied["se"]), (1,0,0))
        delta = paired(a,b,100)
        self.assertEqual((delta["low"],delta["high"],delta["delta"]), (1,1,1))
        self.assertAlmostEqual(delta["p"], .5, delta=.15)
        self.assertEqual(paired(b,a,100)["delta"], -delta["delta"])
        with self.assertRaises(ValueError):
            paired(a,b[:1],100)
        with self.assertRaises(ValueError):
            group_counts(y, g, p+5)

    def test_invalid_predictions_count_as_errors(self):
        y = np.array([0,1,2])
        p = np.array([[0],[1],[3]])
        m = describe(y,np.arange(3),p,y[:,None])
        self.assertEqual(m["invalid"],1)
        self.assertAlmostEqual(m["accuracy"],2/3)
        self.assertAlmostEqual(m["f1"],2/3)
        self.assertAlmostEqual(m["drop"],1/3)

    def test_power_is_scenario_dependent(self):
        n = required_n(300,.009,.02)
        self.assertGreater(required_n(300,.009,.01), 3*n)
        self.assertLess(required_n(300,.009,.02,.8), n)
        self.assertGreater(required_n(300,.009,.02,design_effect=1.25),n)
        with self.assertRaises(ValueError):
            required_n(300,.009,0)

    def test_protect_valid_words_and_negation(self):
        rows = [dict(text=w, corrected=t) for w,t in
                [("düşünmüyorum","düşünüyorum"), ("hızı","hızlı"), ("güzlel","güzel")]]
        self.assertEqual(check_edits(rows, {"düşünüyorum","hızı","hızlı","güzel"}),rows[-1:])
        self.assertEqual(edit_type("çook","çok"), "repeat")
        self.assertEqual(edit_type("güzlel","güzel"), "insert")
        self.assertEqual(edit_type("güzl","güzel"), "delete")

    def test_no_duplicate_role_or_labels_in_forms(self):
        rows = [dict(row_id=str(i), label=label, role="main", text=f"deneme {i} </script>",
                     corrected=f"Düzeltilmiş {i}") for i,label in enumerate(LABELS)]
        with self.assertRaises(ValueError):
            select_main(rows, 6)
        self.assertEqual(len(select_main(rows, 3)),3)
        forms = []
        for name in ("A","B"):
            p, key = review_packet(rows,name)
            self.assertTrue(all(set(r)=={"id","text"} for r in p["items"]))
            self.assertTrue(all(set(r)=={"id","raw","edited"} for r in p["pairs"]))
            forms.append(dict(reviewer=name, form=p["form"], locked=True, answers={r["id"]:"neutral" for r in p["items"]},
                              quality={k:dict(meaning="yes",valid="yes") for k in key}))
        outcomes,summary = reconcile(rows, forms)
        self.assertEqual(summary["main"]["eligible"],3)
        self.assertTrue(all(r["eligible"] for r in outcomes))
        with self.assertRaises(ValueError):
            reconcile(rows, [forms[0],forms[0]])
        with self.assertRaises(ValueError):
            reconcile(rows, [dict(forms[0],locked=False),forms[1]])
        forms[1]["quality"].popitem()
        with self.assertRaises(ValueError):
            reconcile(rows,forms)
        with tempfile.TemporaryDirectory() as tmp:
            prepare_forms(rows,Path(tmp))
            page=(Path(tmp)/"denetim_A.html").read_text(encoding="utf8")
            self.assertEqual(page.count("</script>"),1)
            self.assertIn("connect-src 'none'",page)
