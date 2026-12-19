"""Synthetic controls for the conditional game evaluation."""

import copy
import unittest

import numpy as np
from scipy.optimize import minimize
from sklearn.metrics import roc_auc_score

import compare_v7 as q
import evaluate as v
import test_transfer
import transfer
import v7
import within


class TestV7(unittest.TestCase):
    def setUp(self):
        self.train, self.base, self.clips = test_transfer.demo()
        self.rows, self.refs = q.split(transfer.players(self.clips), "later")

    def test_blindness_and_permutation(self):
        f = q.score(self.train, self.base, v.FULL)
        before = f(self.rows, self.refs, "later")
        blind = [
            {k: r[k] for k in ("group", "round", "x")} for r in reversed(self.rows)
        ]
        after = f(blind, self.refs, "later")
        self.assertEqual(
            set(before), {"v5", "v6", "v6_size", "v7", "v7_size", "v7_no_size"}
        )
        for k in before:
            np.testing.assert_allclose(after[k][::-1], before[k], atol=1e-9)

    def test_match_independent_objective(self):
        pairs = within.pair_indices(self.train)
        m = np.random.default_rng(22).normal(size=(len(self.train), 6))
        rank = v7.Rank(m, pairs)
        z = np.clip((m - m.mean(0)) / np.maximum(m.std(0), 0.05), -3, 3)
        y = np.array([r["y"] for r in self.train])

        def loss(b):
            logshares = np.log(v7.choice((z @ b).reshape(-1, 2)))
            return -(logshares.ravel() @ y) + 5 * np.sum(b**2)

        fit = minimize(
            loss,
            np.ones(6) * 0.1,
            method="SLSQP",
            bounds=[(0, None)] * 6,
            options={"ftol": 1e-12},
        )
        self.assertTrue(fit.success)
        np.testing.assert_allclose(rank.predict(m), z @ fit.x, atol=2e-6)

    def test_personal_cosine(self):
        block = v7.v6.Block(np.array([[-1.0], [1.0]]), np.array([-1.0, 1.0]))

        def make(x, y=None):
            return {
                "group": 42,
                "x": {"size": {"log_duration": x, "log_words": 0}},
                "y": y,
            }

        rows = [make(-2), make(0), make(1), make(None)]
        refs = {42: [make(-1, 0), make(1, 1)]}
        d = v7.direction(rows, refs, ("size",), block)
        np.testing.assert_allclose(d, [-1, 0, 1, 0])
        refs[42].pop()
        np.testing.assert_allclose(v7.direction(rows, refs, ("size",), block), 0)

    def test_size_control(self):
        model = v7.Formula(self.train, self.base)
        before = model.predict(self.rows, self.refs)
        changed = copy.deepcopy(self.rows)
        for r in changed:
            r["x"]["size"]["log_duration"] += 12
        after = model.predict(changed, self.refs)
        np.testing.assert_array_equal(before["v7_no_size"], after["v7_no_size"])

    def test_prior_and_reuse(self):
        f = v7.Formula(self.train, self.base)
        with self.assertRaises(ValueError):
            f.predict(self.train, self.base)
        with self.assertRaises(ValueError):
            f.predict([self.clips[0]], self.refs)
        with self.assertRaises(ValueError):
            v7.Formula(self.train[:-1], self.base)
        bad = copy.deepcopy(self.clips)
        bad[0]["reveal"] = bad[1]["reveal"] = bad[2]["reveal"] = 31
        with self.assertRaises(ValueError):
            q.split(transfer.players(bad), "later")

    def test_four_trios_and_cards(self):
        rr = [
            {
                **copy.deepcopy(self.clips[i]),
                "group": 900,
                "production": 110,
                "round": i // 3,
            }
            for i in range(12)
        ]
        rows, base = q.split(transfer.players(rr), "later")
        self.assertEqual((len(rows), len(base[900])), (9, 3))
        cards = [
            {**r, "round": i, "y": i % 2, "reveal": r["end"] + 1}
            for i, r in enumerate(rr[:4])
        ]
        rows, base = q.split(transfer.players(cards, cards=True), "cards")
        self.assertEqual(rows, cards[2:])
        self.assertEqual(base[900], cards[:2])
        cards[-1]["y"] = 0
        with self.assertRaises(ValueError):
            q.split(transfer.players(cards, cards=True), "cards")

    def test_share_and_ranking(self):
        u = np.array(
            [[1.0, -1.0, 1.0], [5.0, 0.0, -2.0], [0.0, 1.0, 2.0], [0.0, 1.0, 1.0]]
        )
        y = np.array([[0, 0, 1]] * 4)
        np.testing.assert_allclose(v7.choice(u), v7.choice(u + 1234))
        np.testing.assert_allclose(v7.choice(u).sum(1), 1)
        cr, wins, _, calls = q.metrics(u, y)
        np.testing.assert_allclose(cr, [0.5, 0, 1, 0.5])
        np.testing.assert_array_equal(calls, [False, True, False, False])
        for i in range(4):
            self.assertAlmostEqual(wins[i].mean(), roc_auc_score(y[i], u[i]))
        with self.assertRaises(ValueError):
            v7.choice([[0, np.nan]])
        with self.assertRaises(ValueError):
            v7.choice([[2]])

    def test_report_and_suppression(self):
        rounds = [self.rows[i : i + 3] for i in range(0, len(self.rows), 3)]
        u = np.array(
            [[0.0, 0.0, 6.0], [1.0, 0.0, 0.0], [0.0, 1.0, 3.0], [0.0, 1.0, 2.0]]
        )
        scores = {"v7": u, "v5": u[:, ::-1], "v6": u}
        data = q.summary(rounds, scores)
        self.assertEqual(data["position_hits"], [0, 0, 4])
        self.assertEqual(data["v7_minus"]["v6"]["accuracy"]["interval"], [0, 0])
        model = data["models"]["v7"]
        self.assertEqual(model["forced"]["true_kept"], 7)
        self.assertEqual(model["forced"]["false_alarms"], 1)
        self.assertEqual(model["at_90"]["rounds_abstained"], 3)
        self.assertEqual(model["at_90"]["false_picks_correct"], 1)
        self.assertIsNone(q.summary(rounds[:1], {}))
        small = q.summary(rounds[:2], {k: a[:2] for k, a in scores.items()})
        self.assertIsNone(small["v7_minus"]["v6"]["share_mse"]["interval"])
        rounds[0][0]["y"] = 1
        with self.assertRaises(ValueError):
            q.summary(rounds, scores)
