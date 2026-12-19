import unittest

import numpy as np

import evaluate as v
import replication
import v3_followup as study


class BehaviorTests(unittest.TestCase):
    def test_key_free_and_frozen(self):
        rng = np.random.default_rng(42)

        def row(g, y):
            return {
                "group": g,
                "y": y,
                "x": {
                    block: {k: float(rng.normal()) for k in keys.split()}
                    for block, keys in v.FIELDS.items()
                },
            }

        train = [row(i, j % 2) for i in range(12) for j in range(6)]
        refs = {i: [row(i, 0), row(i, 1)] for i in range(12)}
        rows = [row(99, i % 2) for i in range(8)]
        rows[-1]["x"]["voice"]["pitch"] = None
        context = {99: [row(99, 0), row(99, 1), row(99, 0)]}
        params = study.fit(train, refs)
        expected = v.stack(
            replication.design(train, refs),
            *v.labels(train),
            replication.design(rows, context),
        )
        for x in rows + context[99]:
            del x["y"]
        for actual, target in zip(
            study.predict(params, rows, context), expected, strict=True
        ):
            np.testing.assert_allclose(actual, target, atol=1e-10, rtol=0)

    def test_abstentions(self):
        p = np.array([0.4, 0.6, 0.59, 0.9, 0.2])
        votes = np.array(
            [[-1, -1, -1, 0], [1, 1, -1, 1], [1, 1, 1, 1], [1, 1, -1, 0], [1, 1, 1, 1]]
        )
        self.assertEqual(study.selective(p, votes).tolist(), [0, 1, -1, -1, -1])
        rows = [{"group": i % 2, "y": i % 2} for i in range(5)]
        score = study.summarize(rows, p, votes)["three_at_60"]
        self.assertEqual((score["calls"], score["hits"], score["abstain"]), (2, 2, 3))
        self.assertIsNone(study.summarize(rows[:1], p[:1], votes[:1]))
