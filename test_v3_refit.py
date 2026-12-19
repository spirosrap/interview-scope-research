import json
import unittest
from pathlib import Path

import numpy as np

import v3_refit as study


class RefitTests(unittest.TestCase):
    def test_scoring_excludes_labels(self):
        row = {"group": 1, "x": {}, "item": 2, "y": 0}
        self.assertEqual(study.blind(row), {"group": 1, "x": {}})

    def test_paired_metrics_resample_people_and_count_ties_as_false(self):
        y = np.array([0, 1, 0, 1])
        groups = np.array([1, 1, 2, 2])
        old = np.array([0.5, 0.5, 0.1, 0.9])
        new = np.array([0.1, 0.9, 0.9, 0.1])
        result = study.compare(y, groups, old, new)
        self.assertEqual(result["original"]["hits"], 3)
        self.assertEqual(result["refit"]["hits"], 2)
        self.assertEqual(result["refit"]["false_alarms"], 1)
        self.assertEqual(result["refit"]["misses"], 1)
        self.assertEqual(
            result["accuracy_change"], {"difference": -0.25, "interval": [-1, 0.5]}
        )
        self.assertEqual(result["brier_change"]["difference"], 0.28)
        with self.assertRaises(ValueError):
            study.compare(y, groups, old, np.array([0.1, 0.9, np.nan, 0.1]))
        with self.assertRaises(ValueError):
            study.compare(y, np.ones(4), old, new)

    def test_eligibility_requires_both_primary_checks_and_secondary_floor(self):
        def row():
            return {
                "n": 20,
                "always_true_hits": 10,
                "original": {"hits": 10},
                "refit": {"hits": 11},
                "brier_change": {"difference": -0.01},
            }

        results = {name: row() for name in study.EXPECTED}
        self.assertTrue(study.passes(results))
        results["greek"]["refit"]["hits"] = 10
        self.assertFalse(study.passes(results))
        results["greek"] = row()
        results["controlled"]["brier_change"]["difference"] = 0
        self.assertFalse(study.passes(results))
        results["controlled"] = row()
        results["v7/en"]["refit"]["hits"] = 9
        self.assertTrue(study.passes(results))
        results["v7/en"]["refit"]["hits"] = 8
        self.assertFalse(study.passes(results))
        del results["v7/en"]
        with self.assertRaises(ValueError):
            study.passes(results)

    def test_published_totals(self):
        report = json.loads(Path(__file__).with_name("v3_refit.json").read_text())
        results = report["evaluation"]
        self.assertEqual(
            report["eligible_for_further_validation"], study.passes(results)
        )
        for name, r in results.items():
            self.assertEqual((r["original"]["hits"], r["n"]), study.EXPECTED[name])
            for key in ("refit", "original"):
                model = r[key]
                self.assertEqual(
                    model["hits"]
                    + model["false_alarms"]
                    + model["misses"]
                    + r["abstentions"],
                    r["n"],
                )
