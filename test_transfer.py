"""Game-transfer checks on synthetic measurements and fabricated assignments."""

import copy
import unittest

import numpy as np

import calibrate as c
import compare_v6
import evaluate as v
import test_within
import transfer as t


def demo():
    rows, refs = test_within.fixture()
    train, base = c.subset(rows, refs, np.arange(36))
    clips = []
    for i, r in enumerate(rows[36:]):
        clips.append(
            {
                **r,
                "production": i // 12,
                "round": i // 3,
                "start": i * 10,
                "end": i * 10 + 3,
                "reveal": i // 3 * 30 + 24,
                "originally_eligible": True,
                "y": int(i % 3 == 2),
            }
        )
    return train, base, clips


class TestTransfer(unittest.TestCase):
    def test_prospective(self):
        _, _, clips = demo()
        rows, ctx = t.split(t.players(clips), "later")
        self.assertEqual((len(rows), len(ctx)), (12, 4))
        self.assertTrue(all(len(pair) == 3 for pair in ctx.values()))
        for r in rows:
            self.assertTrue(all(a["reveal"] < r["start"] for a in ctx[r["group"]]))
        self.assertFalse(t.split(t.players(clips[:3]), "later")[0])
        for key, value in [("start", 1), ("reveal", 5), ("y", 1), ("production", 3)]:
            bad = copy.deepcopy(clips)
            bad[1][key] = value
            with self.assertRaises(ValueError):
                t.players(bad)
        with self.assertRaises(ValueError):
            t.players(clips[:-1])
        bad = copy.deepcopy(clips)
        for r in bad[:3]:
            r["reveal"] = 32
        with self.assertRaises(ValueError):
            t.split(t.players(bad), "later")

    def test_single_reference_blindness(self):
        train, base, clips = demo()
        people = t.players(clips)
        rows, ctx = t.split(people, "single")
        self.assertEqual((len(rows), len(ctx)), (8, 4))
        self.assertEqual((rows, ctx), t.split(people, "single"))
        for g, rr in ctx.items():
            self.assertEqual([r["y"] for r in rr], [0])
            self.assertEqual(sorted(r["y"] for r in rows if r["group"] == g), [0, 1])
        model = t.one_reference(train, base, v.FULL)
        out = model(rows, ctx)
        flipped = model([{**r, "y": 1 - r["y"]} for r in rows], ctx)
        for k in out:
            np.testing.assert_array_equal(out[k], flipped[k])
        with self.assertRaises(ValueError):
            model(rows, {g: [{**rr[0], "y": 1}] for g, rr in ctx.items()})

    def test_agrees_with_original_truth_map(self):
        train, base, clips = demo()
        rows, ctx = t.split(t.players(clips), "later")
        truth = {g: [r for r in rr if not r["y"]] for g, rr in ctx.items()}
        # Duplicate the one trusted measurement in the full reference set.
        full = {g: [rr[0], {**rr[0], "y": 1}] for g, rr in truth.items()}
        old = c.fit_maps(train, base, v.FULL, 1)(
            c.margins(train, base, rows, full, v.FULL, games=True)
        )
        one = t.one_reference(train, base, v.FULL)(
            rows, {g: rr[:1] for g, rr in truth.items()}
        )
        np.testing.assert_allclose(one["v5_truth"], old["truth_only"])
        np.testing.assert_allclose(one["v5_size"], old["length"])

    def test_cards_and_small_samples(self):
        _, _, clips = demo()
        deck = [{**r, "round": i, "reveal": r["end"] + 2} for i, r in enumerate(clips)]
        people = t.players(deck, cards=True)
        rows, _ = t.split(people, "cards_later")
        self.assertEqual(len(rows), 12)
        targets, retrospective = t.split(people, "cards_random")
        self.assertEqual(len(targets), 16)
        for pair in retrospective.values():
            self.assertEqual([r["y"] for r in pair], [0, 1])
            self.assertFalse(any(a in targets for a in pair))
        self.assertIsNone(
            t.summary(
                rows, {}, np.array([r["group"] == rows[0]["group"] for r in rows])
            )
        )
        for r in deck:
            r["y"] = 0
        self.assertFalse(t.split(people, "cards_random")[0])
        self.assertEqual(len(t.split(people, "picture")[0]), 4)

    def test_summary(self):
        train, base, clips = demo()
        rows, ctx = t.split(t.players(clips), "later")
        predict = compare_v6.fit(train, base, v.FULL)
        out = predict(rows, ctx, external=True)
        mask = np.ones(len(rows), bool)
        mask[:2] = False
        report = t.summary(rows, out, mask)
        small = t.summary(rows, out, np.arange(len(rows)) < 6)
        self.assertIsNone(small["v6_minus"]["v5"]["brier"]["interval"])
        self.assertEqual(report["answers"], 10)
        self.assertEqual(report["productions"], 2)
        self.assertEqual(len(report["omit_video_accuracy_difference_range"]), 2)
        self.assertEqual(
            report["models"]["v6"]["at_90"]["calls"]
            + report["models"]["v6"]["at_90"]["abstain"],
            10,
        )
