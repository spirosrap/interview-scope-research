import unittest

import numpy as np

import evaluate as v
from replication import design, extra, partition, within_speaker


def demo():
    return [
        {
            "group": g,
            "round": i,
            "y": int(j == 1),
            "originally_eligible": (g, i, j) != (21, 1, 1),
            "x": {
                name: {f: i + j for f in fields.split()}
                for name, fields in v.FIELDS.items()
            },
        }
        for g in [21, 22]
        for i in range(2)
        for j in range(3)
    ]


class TestReplication(unittest.TestCase):
    def test_context(self):
        rows = demo()
        refs, targets, eligible, complete = partition(rows, {4})
        self.assertEqual(len(targets), 6)
        self.assertEqual(int(eligible.sum()), 5)
        self.assertEqual(int(complete.sum()), 3)
        x = design(targets, refs)
        for r in rows:
            r["y"] = 1 - r["y"]
        for a, b in zip(x, design(targets, refs), strict=True):
            np.testing.assert_array_equal(a, b)
        self.assertEqual(x[0][0, 0], 0)
        self.assertEqual(x[0][2, 0], 2)

    def test_ineligible_designs(self):
        rows = demo()
        with self.assertRaises(ValueError):
            partition(rows, {21})
        with self.assertRaises(ValueError):
            partition(rows[:-1], set())
        with self.assertRaises(ValueError):
            partition(rows[:-3], set())
        rows[0]["y"] = 1
        with self.assertRaises(ValueError):
            partition(rows, set())

    def test_ordering(self):
        out = within_speaker(
            np.array([0, 1, 0, 1, 0, 0]),
            np.array([1, 1, 2, 2, 2, 3]),
            np.array([0.3, 0.3, 0.8, 0.6, 0.2, 0.7]),
        )
        self.assertEqual(
            out,
            {
                "both_classes": 2,
                "constant_decision": 1,
                "pairs": 3,
                "false_ranked_higher": 1,
                "ties": 1,
            },
        )

    def test_balancing(self):
        m = extra(np.array([0, 0, 0, 1]), np.array([1, 1, 1, 2]), np.zeros(4))
        self.assertEqual(m["always_true_hits"], 3)
        self.assertEqual(m["balanced_accuracy"], 0.5)
        self.assertEqual(m["equal_speaker_accuracy"], 0.5)
