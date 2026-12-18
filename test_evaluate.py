import unittest

import numpy as np

import evaluate as v


class TestEvaluation(unittest.TestCase):
    def test_boundaries_and_ties(self):
        scores = np.array([0.9, 0.1, 0.9, 0.1, 0.5, 0.8, 0.99])
        votes = np.array([[1, 2], [-1, -2], [1, -2], [0, -1], [1, 1], [1, 1], [-1, -1]])
        self.assertEqual(
            v.decide(scores, votes, 0.9).tolist(), [1, 0, -1, -1, -1, -1, -1]
        )
        with self.assertRaises(ValueError):
            v.decide(np.array([np.nan]), np.ones((1, 2)), 0.9)

    def test_zero_and_one_sided_calls(self):
        a = v.describe(
            np.array([0, 0, 1]),
            np.array([1, 1, 2]),
            np.array([0.85, 0.88, 0.78]),
            np.ones((3, 2)),
        )
        self.assertIsNone(a["agree90"]["accuracy"])
        self.assertIsNone(a["agree80"]["true"]["precision"])
        self.assertEqual(a["agree80"]["false_alarms"], 2)
        self.assertEqual(a["agreement"]["false"]["hits"], 1)
        self.assertEqual(a["agreement"]["false"]["groups"], 2)
        self.assertIsNone(a["agreement"]["false"]["interval"])

    def test_group_isolation(self):
        groups = np.repeat(np.arange(15), 4)
        y = np.tile([0, 1], 30)
        rng = np.random.default_rng(21)
        xs = [rng.normal(size=(len(y), 3)) for _ in range(2)]
        xs[0][:, 1] = np.nan
        p, votes = v.held_out(xs, y, groups)
        a, b = next(v.folds(groups, 5))
        self.assertFalse(set(groups[a]) & set(groups[b]))
        y[b] = 1 - y[b]
        p2, votes2 = v.held_out(xs, y, groups)
        np.testing.assert_array_equal(votes[b], votes2[b])
        np.testing.assert_array_equal(p[b], p2[b])

    def test_enrollment(self):
        records = [
            {
                "group": 1,
                "item": i,
                "y": y,
                "q": {"face": 20, "duration": 1 + y * 0.2},
                "x": {"face": {}, "size": {"log_duration": i + y, "log_words": i - y}},
            }
            for i in range(1, 5)
            for y in [0, 1]
        ]
        records[-1]["q"]["face"] = 1
        rows, ref, mask = v.controlled(records, True)
        self.assertEqual(len(rows), 4)
        self.assertTrue(mask.all())
        np.testing.assert_equal(v.matrix(rows, ("size",), ref)[0], [1, 1])
        np.testing.assert_equal(v.matrix(rows, ("size",), ref, False)[0], [0.5, 1.5])
        with self.assertRaises(ValueError):
            v.matrix(rows, ("size",), {1: rows})
        with self.assertRaises(ValueError):
            v.controlled(records + records[:1], True)

    def test_missing_data(self):
        a = np.array([[0.0], [1.0], [np.nan], [2.0]])
        y = np.array([0, 1, 1, 0])
        self.assertEqual(v.base_score(a, y, a)[2], v.base_score(a, y, a)[1])
        np.testing.assert_array_equal(v.base_score(a * np.nan, y, a), np.zeros(4))


if __name__ == "__main__":
    unittest.main()
