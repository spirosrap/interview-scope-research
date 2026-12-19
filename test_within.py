import copy
import functools
import operator
import unittest

import numpy as np

import evaluate as v
import within as w


def fixture():
    rng = np.random.default_rng(11)
    rows = []
    for g in range(10):
        for item in range(1, 5):
            for y in range(2):
                x = {
                    b: {f: float(rng.normal()) + g + 0.25 * y for f in fields.split()}
                    for b, fields in v.FIELDS.items()
                }
                rows.append(
                    {
                        "group": g,
                        "item": item,
                        "y": y,
                        "x": x,
                        "q": {"duration": 4, "face": 30},
                    }
                )
    return v.controlled(rows, True)[:2]


class TestWithin(unittest.TestCase):
    def test_invariance_to_offsets_and_order(self):
        data, refs = fixture()
        groups = {0, 1}
        train = [r for r in data if r["group"] not in groups]
        test = [r for r in data if r["group"] in groups]
        a = w.score(train, refs, test, refs, v.FULL)
        for r in data + functools.reduce(operator.iadd, refs.values(), []):
            for features in r["x"].values():
                for k in features:
                    features[k] += 100 * r["group"]
        b = w.score(train[::-1], refs, test, refs, v.FULL)
        for name in w.MODELS[1:]:
            np.testing.assert_allclose(a[name][0], b[name][0], atol=1e-8)
            np.testing.assert_allclose(a[name][1], b[name][1], atol=1e-8)

    def test_test_labels_do_not_affect_scores(self):
        rows, refs = fixture()
        train, test = rows[:48], rows[48:]
        scores = w.score(train, refs, test, refs, v.FULL)
        for r in test:
            del r["y"]
        check = w.score(train, refs, test, refs, v.FULL)
        for name in w.MODELS:
            np.testing.assert_array_equal(scores[name][0], check[name][0])
        flipped = copy.deepcopy(refs)
        for pair in flipped.values():
            for r in pair:
                r["y"] = 1 - r["y"]
        other = w.score(train, refs, test, flipped, v.FULL)
        for name in w.MODELS:
            sign = -1 if name == "personal_direction" else 1
            np.testing.assert_allclose(
                sign * scores[name][0], other[name][0], atol=1e-10
            )

    def test_malformed_pairs_and_enrollment(self):
        rows, refs = fixture()
        with self.assertRaises(ValueError):
            w.pair_indices(rows[1:])
        with self.assertRaises(ValueError):
            w.pair_indices(rows + rows[:2])
        with self.assertRaises(ValueError):
            w.personal_contributions(rows, {0: rows[:2]}, ("size",), np.ones(2))
        wrong = {0: refs[1]}
        with self.assertRaises(ValueError):
            w.personal_contributions(rows[:2], wrong, ("size",), np.ones(2))

    def test_pair_weighting_ties_and_coverage(self):
        rows = [{"group": g, "round": 1, "y": y} for g in (1, 2) for y in (0, 1, 0)]
        scores = np.array([0.1, 0.2, 0.2, 4, 1, 5])
        pred, agree = w.decisions(scores, np.column_stack([scores, -scores]))
        rank = w.ranking(rows, scores, pred, True)
        self.assertEqual((rank["pairs"], rank["wins"], rank["ties"]), (4, 1, 1))
        self.assertEqual(rank["accuracy"], 0.375)
        self.assertEqual(rank["top_credit"], 0.5)
        self.assertEqual(rank["omit_one_range"], [0, 0.75])
        self.assertEqual(rank["constant_decisions"], 2)
        self.assertEqual(w.decision_counts(*v.labels(rows), agree)["abstain"], 6)
        self.assertIsNone(
            w.decision_counts(*v.labels(rows), agree)["false"]["precision"]
        )

    def test_missing_and_constant_cast_no_vote(self):
        rows, refs = fixture()
        for r in rows + functools.reduce(operator.iadd, refs.values(), []):
            r["x"]["size"] = {"log_duration": None, "log_words": 2.0}
        d = w.enrollment(rows, refs, ("size",))
        a, b = w.fit_paired(d, w.pair_indices(rows))
        np.testing.assert_equal(a, [0, 0])
        np.testing.assert_equal(b, [0, 0])
        np.testing.assert_equal(
            w.personal_contributions(rows, refs, ("size",), a), np.zeros(len(rows))
        )


if __name__ == "__main__":
    unittest.main()
