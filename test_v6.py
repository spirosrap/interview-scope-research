"""Synthetic controls and a separate numerical implementation of V6."""

import copy
import unittest

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.kernel_ridge import KernelRidge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import RobustScaler

import calibrate as c
import compare_v6 as compare
import evaluate as v
import test_extension
import test_within
import v6


def independent(train, base, test, context):
    """Unroll every equation with alternative solvers on a complete synthetic table."""

    def inputs(rows, refs, ch):
        def raw(r):
            return np.array([r["x"][b][f] for b in ch for f in v.FIELDS[b].split()])

        values = []
        for r in rows:
            x = raw(r)
            diff = x - np.mean([raw(a) for a in refs[r["group"]]], axis=0)
            values.append(np.r_[x, diff] if ch == ("size",) else diff)
        return np.array(values)

    y, g = v.labels(train)
    columns = v.FULL + v.SIZE
    xs = [inputs(train, base, ch) for ch in columns]
    query = [inputs(test, context, ch) for ch in columns]

    def compute(tr, targets):
        predictions = []
        for x, q in zip(xs, targets, strict=True):
            scale = RobustScaler().fit(x[tr])
            z = np.clip(scale.transform(x[tr]) * 1.349, -3, 3)
            t = np.clip(scale.transform(q) * 1.349, -3, 3)
            squared = ((z[None, :, :] - z[:, None, :]) ** 2).sum(axis=2)
            gamma = 1 / np.median(squared[squared > 0])
            for model in [
                KernelRidge(alpha=10 * z.shape[1], kernel="linear"),
                KernelRidge(alpha=10, kernel="rbf", gamma=gamma),
            ]:
                predictions.append(model.fit(z, 2 * y[tr] - 1).predict(t))
        return np.array(predictions).T

    oof = np.empty((len(y), 10))
    splitter = GroupKFold(n_splits=5, shuffle=True, random_state=v.SEED)
    for tr, te in splitter.split(y, groups=g):
        if not set(g[tr]).isdisjoint(g[te]):
            raise AssertionError("Overlapping folds")
        oof[te] = compute(tr, [x[te] for x in xs])
    test_margins = compute(np.arange(len(y)), query)

    def transform(x):
        return np.clip(
            (x - oof.mean(axis=0)) / np.maximum(0.05, oof.std(axis=0)), -3, 3
        )

    z = transform(oof)

    def objective(b):
        return np.logaddexp(0, (1 - 2 * y) * (b[0] + z @ b[1:])).sum() + 5 * np.sum(
            b[1:] ** 2
        )

    result = minimize(
        objective,
        np.zeros(11),
        method="SLSQP",
        bounds=[(None, None)] + [(0, None)] * 10,
        options={"ftol": 1e-12},
    )
    if not result.success:
        raise AssertionError(result.message)
    return expit(result.x[0] + transform(test_margins) @ result.x[1:])


class TestV6(unittest.TestCase):
    def setUp(self):
        rows, refs = test_within.fixture()
        self.train, self.base = c.subset(rows, refs, np.arange(48))
        self.test, self.ctx = c.subset(rows, refs, np.arange(48, len(rows)))
        self.model = v6.Formula(self.train, self.base)

    def test_independent_math(self):
        expected = independent(self.train, self.base, self.test, self.ctx)
        self.assertTrue(np.ptp(expected) > 0.01)
        np.testing.assert_allclose(
            self.model.predict(self.test, self.ctx)["v6"], expected, atol=1e-6
        )
        for model in self.model.combiners.values():
            self.assertTrue((model.weights >= 0).all())

    def test_no_answer_key_or_order(self):
        def blind(r):
            return {"group": r["group"], "x": r["x"]}

        def hide(refs):
            return {g: [blind(r) for r in pair[::-1]] for g, pair in refs.items()}

        original = self.model.predict(self.test, self.ctx)
        new = v6.Formula(self.train, hide(self.base)).predict(
            [blind(r) for r in self.test[::-1]], hide(self.ctx)
        )
        for key in original:
            np.testing.assert_allclose(original[key], new[key][::-1], atol=1e-10)
        with self.assertRaisesRegex(ValueError, "reused"):
            self.model.predict(
                self.test, {**self.ctx, self.test[0]["group"]: self.test[:1]}
            )

    def test_size_ablation_and_speaker_offsets(self):
        baseline = self.model.predict(self.test, self.ctx)
        rows, refs = copy.deepcopy((self.test, self.ctx))
        for r in rows + [a for rr in refs.values() for a in rr]:
            for name, block in r["x"].items():
                if name != "size":
                    for key in block:
                        block[key] += 11 * r["group"]
        shifted = self.model.predict(rows, refs)
        for key in baseline:
            np.testing.assert_allclose(shifted[key], baseline[key], atol=1e-10)
        for r in rows:
            r["x"]["size"]["log_duration"] += 20
        np.testing.assert_allclose(
            self.model.predict(rows, refs)["v6_no_size"], baseline["v6_no_size"]
        )

    def test_constants_and_missing(self):
        x = np.array([[1, np.nan], [1, np.nan], [1, np.nan]])
        for block in [x, x[:, 1:]]:
            np.testing.assert_array_equal(
                v6.Block(block, np.ones(3)).predict(block), np.zeros((3, 2))
            )
        m = v6.Block(np.array([[0], [0], [0], [0], [0], [1], [np.nan]]), np.ones(7))
        np.testing.assert_array_equal(
            m.transform(np.array([[np.nan], [0], [30]])), [[0], [0], [3]]
        )

    def test_prior_visual_fragments_excluded(self):
        old, extra = test_extension.demo()
        previous = [r for r in extra if r["group"] == 21][:1]
        rows, ctx, matched, audit = compare.new_cohort(old, previous, extra)
        self.assertEqual(set(ctx), {22, 23})
        self.assertEqual(audit["previously_measured_speakers"], 22)
        self.assertEqual(len(rows), 12)
        self.assertEqual(matched.sum(), 8)

    def test_paired_resampling_and_abstention(self):
        rows = self.test[:6] + self.test[6:8]
        y, _ = v.labels(rows)
        v5 = np.r_[1 - y[:6], y[6:]]
        v6_scores = 1 - v5
        summary = compare.report(
            rows, {"v6": v6_scores, "v5": v5, "ties": np.full(len(y), 0.5)}
        )
        delta = summary["v6_minus"]["v5"]
        self.assertEqual((delta["corrected"], delta["regressed"]), (6, 2))
        self.assertEqual(
            delta["accuracy"], {"difference": 0.5, "interval": [-1.0, 1.0]}
        )
        self.assertEqual(delta["brier"]["difference"], -0.5)
        self.assertEqual(summary["models"]["ties"]["forced"]["missed_false"], 4)
        self.assertEqual(summary["models"]["ties"]["at_90"]["abstain"], 8)
        self.assertEqual(summary["models"]["v6"]["at_90"]["calls"], 8)

    def test_external_and_controlled_keys(self):
        predict = compare.fit(self.train, self.base, v.FULL)
        with self.assertRaisesRegex(ValueError, "share a person"):
            predict(self.train, self.base)
        a = predict(self.test, self.ctx)
        b = predict([{**r, "y": 1 - r["y"]} for r in self.test], self.ctx)
        for name in a:
            np.testing.assert_array_equal(a[name], b[name])
