"""Synthetic checks for personalized speech ranking and external evaluation."""

import copy
import unittest

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

import compare_v7
import compare_v8 as study
import evaluate
import test_transfer
import v8


class TestV8(unittest.TestCase):
    def setUp(self):
        self.train, self.base, self.clips = test_transfer.demo()
        self.rows, self.refs = study.allocate(self.clips, True)

    def test_hidden_keys_and_permutations(self):
        predictor = compare_v7.score(self.train, self.base, evaluate.SPEECH)
        original, old = study.features(self.rows, self.refs, predictor)
        self.assertEqual(original.shape, (4, 3, 49))
        np.testing.assert_allclose(original.mean(axis=1), 0, atol=1e-14)
        permuted = [{k: r[k] for k in ("group", "round", "x")} for r in self.rows[::-1]]
        changed, controls = study.features(permuted, self.refs, predictor)
        np.testing.assert_allclose(changed, original[::-1, ::-1], atol=1e-12)
        for k in ("v5", "v6", "v7", "v7_size"):
            np.testing.assert_allclose(controls[k], old[k][::-1, ::-1], atol=1e-12)
        # Only the length-aware controls may use the size fields.
        altered = copy.deepcopy(self.rows)
        for r in altered:
            r["x"]["size"]["log_duration"] += 10
            r["x"]["size"]["log_words"] += 10
        np.testing.assert_allclose(
            study.features(altered, self.refs, predictor)[0], original
        )

    def test_midranks_and_missing_measurements(self):
        x = np.array([[[2, np.nan, 1], [2, 4, 1], [5, 2, 1]]])
        np.testing.assert_array_equal(
            v8.midrank(x), [[[-0.5, 0, 0], [-0.5, 1, 0], [1, -1, 0]]]
        )
        zero = np.zeros(len(self.rows))
        rows = copy.deepcopy(self.rows)
        rows[0]["x"]["voice"]["pitch"] = None
        m = v8.design(rows, self.refs, zero)
        self.assertTrue(np.isfinite(m).all())
        np.testing.assert_array_equal(m[0, 0, [1, 13, 25, 37]], 0)

    def test_reference_contrast_and_odd_one_out(self):
        trio = self.rows[:3]
        for r, value in zip(self.refs[trio[0]["group"]], [0.0, 2.0, 10.0], strict=True):
            r["x"]["voice"]["pitch"] = value
        for r, value in zip(trio, [0.0, 3.0, 12.0], strict=True):
            r["x"]["voice"]["pitch"] = value
        z = v8.design(trio, self.refs, [-9, 0, 8])[0]
        np.testing.assert_array_equal(z[:, 0], [-3, 0, 3])
        np.testing.assert_array_equal(z[:, 1], [-1, 0, 1])
        # Absolute distances to the reference median are 2, 1 and 10.
        np.testing.assert_array_equal(z[:, 13], [0, -1, 1])
        # Relative similarities to the designated false reference are -9, -5 and 9.
        np.testing.assert_array_equal(z[:, 25], [-1, 0, 1])
        # Mean distances to the other test claims are 7.5, 6 and 10.5.
        np.testing.assert_array_equal(z[:, 37], [0, -1, 1])

    def test_invalid_references(self):
        bad = copy.deepcopy(self.clips)
        for r in bad[:3]:
            r["reveal"] = bad[3]["start"]
        with self.assertRaises(ValueError):
            study.allocate(bad, True)
        with self.assertRaises(ValueError):
            study.allocate(self.clips[:-3], True)
        g = self.rows[0]["group"]
        bad = list(self.rows)
        bad[0] = self.refs[g][0]
        with self.assertRaises(ValueError):
            v8.design(bad, self.refs, np.zeros(len(bad)))
        self.refs[g][1] = self.refs[g][0]
        with self.assertRaises(ValueError):
            v8.design(self.rows, self.refs, np.zeros(len(self.rows)))

    def test_independent_penalized_solution(self):
        rng = np.random.default_rng(182)
        x = rng.normal(size=(7, 3, 49))
        y = np.eye(3)[x[:, :, 0].argmax(1)]
        group = np.array([0] * 4 + [1] * 2 + [2])

        # Use original coordinates, numerical derivatives and explicit source means.
        def loss(beta):
            nll = -(log_softmax(x @ beta, axis=1) * y).sum(axis=1)
            return (
                7 * (nll[:4].mean() + nll[4:6].mean() + nll[6]) / 3
                + beta[0] ** 2
                + 200 * (beta[1:] @ beta[1:])
            )

        other = minimize(
            loss,
            np.zeros(49),
            method="SLSQP",
            bounds=[(0, None)] + [(None, None)] * 48,
            options={"ftol": 1e-12},
        )
        self.assertTrue(other.success)
        beta = v8.fit(x, y, group, study.FROZEN)
        np.testing.assert_allclose(beta, other.x, atol=2e-6)
        self.assertEqual(v8.fit(-x, y, group, ("prior", 0))[0], 0)
        self.assertEqual(v8.fit(x, y, group, ("relative", 400))[0], 0)

    def test_nested_selection_never_sees_held_keys(self):
        rng = np.random.default_rng(16)
        x = rng.normal(size=(9, 3, 49))
        y = np.eye(3)[np.arange(9) % 3]
        group = np.arange(9) // 3
        original = v8.develop(x, y, group)[0]
        y[:3] = np.roll(y[:3], 1, axis=1)
        changed = v8.develop(x, y, group)[0]
        np.testing.assert_array_equal(changed[:3], original[:3])
        self.assertEqual(v8.select(x * 0, y, group)[0], ("joint", 400))

    def test_correct_version_names_ties_and_errors(self):
        y = np.array([r["y"] for r in self.rows]).reshape(-1, 3)
        scores = {
            "v8": y * 5,
            "v7": -y,
            "v6": y * 0,
            "v5": y,
            "prior": y * 0.1,
            "v7_size": -y,
        }
        result = study.summary(self.rows, scores)
        m = result["models"]
        self.assertEqual(m["v8"]["at_90"]["rounds_called"], 4)
        self.assertEqual(m["v7"]["forced"]["false_alarms"], 4)
        self.assertEqual(m["v7"]["forced"]["missed_false"], 4)
        self.assertEqual(m["v5"]["at_90"]["rounds_abstained"], 4)
        self.assertAlmostEqual(m["v6"]["accuracy"], 1 / 3, places=6)
        self.assertAlmostEqual(m["v6"]["log_loss"], np.log(3), places=6)
        self.assertEqual(result["v8_minus"]["v7"]["accuracy"]["interval"], [1, 1])
        self.assertEqual(result["v8_minus"]["v5"]["accuracy"]["difference"], 0)
