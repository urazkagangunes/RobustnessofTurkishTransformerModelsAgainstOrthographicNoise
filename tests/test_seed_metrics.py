import unittest

from scripts.probe_report import estimate, subgroup_cell
from scripts.seed_metrics import (
    EXTERNAL, GRID, SEEDS, expected_runs, indexed_runs, review_metrics, summarize, validation_metrics,
)


def predictions(values):
    return [dict(row_id=str(i), group=str(i), truth=i, base=i, pred=p)
            for i, p in enumerate(values)]


def grid():
    return {name: predictions([0, 1, 2]) for name in ("original", *GRID, EXTERNAL)}


class SeedReportTests(unittest.TestCase):
    def test_full_matrix_and_audit(self):
        required = expected_runs(SEEDS)
        self.assertEqual(len(required), 81)
        self.assertNotIn(("char-svm", "G", 42), required)
        self.assertIn(("turkishbertweet", "E", 44), required)
        rows = [dict(model=m, arm=a, seed=str(s)) for m, a, s in required]
        audit = dict(predictions={f"{m}-{s}-{a}": "hash" for m, a, s in required})
        self.assertEqual(set(indexed_runs(rows, SEEDS, audit)), required)
        for invalid in (rows[1:], rows + rows[:1]):
            with self.assertRaises(ValueError):
                indexed_runs(invalid, SEEDS, audit)
        audit["predictions"].popitem()
        with self.assertRaisesRegex(ValueError, "audit"):
            indexed_runs(rows, SEEDS, audit)

    def test_std_is_sample_sd_across_seed_means(self):
        rows = []
        for seed, mistakes in zip(SEEDS, (0, 3, 6)):
            panels = grid()
            for name in GRID[:mistakes]:
                panels[name] = predictions([1, 2, 0])
            metrics = validation_metrics(panels, {})
            rows.append(dict(seed=seed, **metrics))
        result = summarize(rows, SEEDS)
        self.assertEqual(result["grid_f1"], .75)
        self.assertEqual(result["grid_f1_sd"], .25)
        self.assertEqual(result["drop"], .25)
        self.assertEqual(estimate(result, "grid_f1"), "75,00 ± 25,00")
        self.assertIsNone(summarize(rows[:1], (42,))["grid_f1_sd"])
        for bad in (rows[:2], rows[:2] + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(bad, SEEDS)

    def test_grid_rejects_shifted_missing_or_inconsistent_predictions(self):
        ref = {}
        validation_metrics(grid(), ref)
        panels = grid()
        panels[GRID[0]].reverse()
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            validation_metrics(panels, ref)
        panels = grid()
        panels[GRID[0]][0]["base"] = 1
        with self.assertRaisesRegex(ValueError, "Clean predictions"):
            validation_metrics(panels, ref)
        panels = grid()
        del panels[GRID[-1]]
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            validation_metrics(panels, ref)
        panels = grid()
        panels[EXTERNAL][0]["truth"] = 2
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            validation_metrics(panels, ref)

    def test_review_uses_ids_and_distinguishes_raw_from_corrected(self):
        panel = {"2": 0, "1": 2, "0": 1}
        rows = predictions([1, 2, 0])
        result = review_metrics(rows, panel)
        self.assertEqual(result["review_raw_source"], 0)
        self.assertEqual(result["review_raw_consensus"], 1)
        self.assertEqual(result["review_corrected_source"], 1)
        self.assertEqual(result["review_corrected_consensus"], 0)
        with self.assertRaisesRegex(ValueError, "Mismatched"):
            review_metrics(rows[1:] + rows[1:2], panel)

    def test_subgroup_denominator_is_not_tripled(self):
        rows = [dict(seed=str(s), flips=str(i), n="10") for i, s in enumerate(SEEDS)]
        self.assertEqual(subgroup_cell(rows, SEEDS), "10,00 ± 10,00 (n=10)")
        self.assertEqual(subgroup_cell([], SEEDS), "–")
        with self.assertRaises(ValueError):
            subgroup_cell(rows[:-1], SEEDS)
        rows[-1]["n"] = "9"
        with self.assertRaises(ValueError):
            subgroup_cell(rows, SEEDS)
