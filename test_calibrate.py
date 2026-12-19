"""Synthetic controls for personalized calibration. No study files are loaded."""

import copy
import unittest
from unittest.mock import patch

import numpy as np

import calibrate as c
import evaluate as v
import test_within
import within as w


class PersonalCalibration(unittest.TestCase):
    def setUp(self):
        rows, refs = test_within.fixture()
        self.train, self.base = c.subset(rows, refs, np.arange(48))
        self.test, self.ctx = c.subset(rows, refs, np.arange(48, len(rows)))

    def test_depth_and_enrollment_integrity(self):
        for k in (1, 2, 3):
            rows, context = c.reserve(self.test, self.ctx, k)
            self.assertEqual(len(rows), 4 * (4 - k))
            self.assertTrue(all(r["item"] > k for r in rows))
            self.assertTrue(all(len(rr) == 2 * k for rr in context.values()))
        partial, _ = c.reserve(self.test[1:], self.ctx, 2)
        self.assertTrue(all(r["group"] != self.test[0]["group"] for r in partial))
        with self.assertRaises(ValueError):
            c.reserve(self.test + self.test[:2], self.ctx, 2)
        with self.assertRaises(ValueError):
            c.margins(self.train, self.base, self.train, self.base, v.FULL)
        with self.assertRaises(ValueError):
            c.margins(self.train, self.base, self.test, context, v.FULL)

    def test_unseen_outcomes_v4_and_warmups(self):
        old = w.score(self.train, self.base, self.test, self.ctx, v.FULL)
        blind = [{k: r[k] for k in ("x", "group", "item")} for r in self.test]
        x = c.margins(self.train, self.base, blind, self.ctx, v.FULL, audit=True)
        for i, key in ((0, "paired"), (1, "personal_direction"), (3, "length")):
            np.testing.assert_allclose(x[:, i], old[key][0], atol=1e-8)
        perturbed = copy.deepcopy(self.ctx)
        for rr in perturbed.values():
            for r in rr:
                if r["y"] == 1:
                    for block in r["x"].values():
                        for key in block:
                            block[key] += 20
        y = c.margins(self.train, self.base, blind, perturbed, v.FULL)
        np.testing.assert_array_equal(x[:, 2], y[:, 2])
        self.assertFalse(np.allclose(x[:, 1], y[:, 1]))
        flip = copy.deepcopy(self.ctx)
        for pair in flip.values():
            for r in pair:
                r["y"] = 1 - r["y"]
        z = c.margins(self.train, self.base, blind, flip, v.FULL)
        np.testing.assert_array_equal(x[:, [0, 3]], z[:, [0, 3]])
        np.testing.assert_allclose(x[:, 1], -z[:, 1])

    def test_three_unlabelled_warmup_inputs(self):
        rows, ctx = c.reserve(self.test, self.ctx, 3)
        out = c.fit_maps(self.train, self.base, v.FULL, 3)(
            c.margins(self.train, self.base, rows, ctx, v.FULL)
        )
        warmups = [
            {"group": r["group"], "prompt": r["item"], "x": r["x"]}
            for rr in ctx.values()
            for r in rr
            if r["y"] == 0
        ]
        queries = [
            {"group": r["group"], "prompt": j, "x": r["x"]}
            for j, r in enumerate(rows, 4)
        ]

        def run(a, b):
            return c.three_warmups(self.train, self.base, a, b)

        np.testing.assert_allclose(run(warmups, queries), out["truth_only"], atol=2e-6)
        for a, b in [
            (warmups[1:], queries),
            (warmups, queries + queries[:1]),
            (warmups, queries + warmups[:1]),
            (warmups, [{**q, "y": 1} for q in queries]),
        ]:
            with self.assertRaises(ValueError):
                run(a, b)

    def test_cross_fit_withheld_groups(self):
        recorded = []

        def audit(train, base, test, ctx, channels):
            a = {r["group"] for r in train}
            b = {r["group"] for r in test}
            self.assertTrue(a.isdisjoint(b))
            self.assertEqual(set(ctx), b)
            self.assertEqual(set(base), a)
            self.assertTrue(a.isdisjoint(self.ctx) and b.isdisjoint(self.ctx))
            recorded.extend(b)
            return compute(train, base, test, ctx, channels, audit=True)

        compute = c.margins
        with patch.object(c, "margins", side_effect=audit):
            apply = c.fit_maps(self.train, self.base, v.FULL, 1)
        self.assertEqual(sorted(recorded), sorted(self.base))
        margin = c.margins(self.train, self.base, self.test, self.ctx, v.FULL)
        probs = apply(margin)
        self.assertTrue(all(((p >= 0) & (p <= 1)).all() for p in probs.values()))
        margin[:, 1] += 10
        changed = apply(margin)
        for name in ("unlabelled", "truth_only", "length"):
            np.testing.assert_array_equal(probs[name], changed[name])

    def test_boundaries_precision_and_speaker_bootstrap(self):
        q = np.array([0.1, 0.9, 0.5, 0.5] * 3)
        report = c.outcomes(
            self.test, {"personalized": q, "unlabelled": q, "length": q}
        )
        stats = report["models"]["personalized"]
        self.assertEqual(stats["at_90"]["calls"], 6)
        self.assertEqual(stats["at_90"]["hits"], 6)
        self.assertEqual(stats["forced"]["false_alarms"], 0)
        self.assertEqual(stats["forced"]["hits"], 9)
        self.assertEqual(stats["brier"], 0.13)
        self.assertEqual(
            report["personalized_minus"]["length"]["speaker_interval"], [0, 0]
        )
        y, g = v.labels(self.test)
        a = c.compare(y, g, np.where(g == g[0], y, 1 - y), np.full(len(y), 0.5))
        self.assertEqual(a, {"difference": 0.25, "speaker_interval": [-0.25, 0.75]})

    def test_speech_folds(self):
        rows = (
            self.train
            + self.test
            + [r for pair in [*self.base.values(), *self.ctx.values()] for r in pair]
        )
        report = c.speech(rows)
        self.assertEqual(report["speakers"], 10)
        self.assertEqual(report["answers"], 60)
        self.assertEqual(report["models"]["constant"]["brier"], 0.25)
