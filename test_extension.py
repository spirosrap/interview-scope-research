"""Synthetic checks for the controlled extension. No recording data are needed."""

import copy
import unittest

import numpy as np

import check_conditions
import evaluate as v
import extension as e


def demo():
    rng = np.random.default_rng(306)
    old, added = [], []
    for g in range(196):
        for i in range(1, 5):
            for y in range(2):
                x = {
                    b: {f: float(rng.normal()) + 0.15 * y for f in fields.split()}
                    for b, fields in v.FIELDS.items()
                }
                duration = 4.0 + (2 if i == 3 and y else 0)
                q = {
                    "duration": duration,
                    "face": 50,
                    "pose": 10,
                    "samples": 60,
                    "pose_samples": 12,
                }
                key = {"group": g, "item": i, "y": y}
                if g < 24:
                    added.append(
                        {**key, "x": {b: x[b] for b in e.VISUAL}, "q": q.copy()}
                    )
                # 16 training speakers, one with just one complete test pair.
                # Five more have visual measurements but no paired references.
                visual = (g < 16 and not (g == 15 and i >= 3 and y)) or (
                    16 <= g < 21 and y and (g < 20 or i < 4)
                )
                if not visual:
                    x = {b: z for b, z in x.items() if b not in e.VISUAL}
                    q = {"duration": duration}
                old.append({**key, "x": x, "q": q})
    return old, added


class TestExtension(unittest.TestCase):
    def test_split_and_end_to_end(self):
        old, added = demo()
        old_copy = copy.deepcopy(old)
        train, refs, rows, context, masks, audit = e.split(old, added[::-1])
        self.assertEqual(audit["overlap"], 145)
        self.assertEqual(len(train), 92)
        self.assertFalse(set(context) & set(refs))
        self.assertEqual({r["group"] for r in rows}, set(range(16, 24)))
        self.assertEqual(
            {r["group"] for r, flag in zip(rows, masks["primary"]) if flag},
            {21, 22, 23},
        )
        self.assertTrue(all(r["item"] != 1 for r in rows))
        self.assertEqual(int(masks["primary_matched"].sum()), 12)
        result = e.run(old, added)
        self.assertEqual(result["primary"]["n"], 18)
        self.assertEqual(result["expanded"]["n"], 48)
        self.assertEqual(old, old_copy)

    def test_condition_audit(self):
        old, revised, summaries = [], [], []
        for i in range(1, 5):
            for y, name in enumerate(["TRUTH", "LIE"]):
                a = {"filename": f"{name}_example_one_{i}.wav", "label": str(y)}
                old.append(a)
                revised.append(
                    {**a, "participant_id": "test", "question_number": str(i)}
                )
                summaries.append({"group": 1, "item": i, "y": y})
        result = check_conditions.compare(old, revised[::-1], summaries)
        self.assertEqual(result, {"speakers": 1, "recordings": 8})
        for field, value in [
            ("label", "1"),
            ("participant_id", "other"),
            ("question_number", "2"),
        ]:
            bad = [{**revised[0], field: value}, *revised[1:]]
            with self.assertRaises(ValueError):
                check_conditions.compare(old, bad, summaries)

    def test_duration_audit(self):
        files = [{"filename": name} for name in ["a", "b"]]
        table = [{"q": {"duration": x}} for x in [1, 2]]
        audio = [
            {**r, "audio_duration": d}
            for r, d in zip(files, ["1.04", "2.3"], strict=True)
        ]
        self.assertEqual(
            check_conditions.duration_check(files, table, audio[::-1]),
            {"over_150ms": 1, "max_seconds": 0.3},
        )
        audio[0]["audio_duration"] = "nan"
        with self.assertRaises(ValueError):
            check_conditions.duration_check(files, table, audio)

    def test_fail_closed(self):
        old, extra = demo()
        for bad in [
            [extra[0], extra[0]],
            [{**extra[0], "group": 300}],
            [{**extra[0], "q": {**extra[0]["q"], "face": 49}}],
            [{**extra[-1], "q": {**extra[-1]["q"], "duration": 100}}],
            [{**extra[-1], "x": {**extra[-1]["x"], "voice": {}}}],
        ]:
            with self.assertRaises(ValueError):
                e.merge(old, bad)

    def test_speaker_resampling(self):
        rows = [
            {"group": g, "item": i, "y": y}
            for g in range(2)
            for i in range(2, 5)
            for y in [0, 1]
        ]
        # All three pairs per speaker move together. Only one speaker calls false.
        a = np.array([-1, 1] * 3 + [-1, -2] * 3)
        stats = e.intervals(rows, a, np.zeros(12))
        self.assertEqual(stats["ranking"]["interval"], [0, 1])
        self.assertEqual(stats["accuracy"]["estimate"], 0.75)
        self.assertEqual(stats["ranking_minus_length"]["estimate"], 0.0)
        self.assertEqual(stats["accuracy_minus_length"]["estimate"], 0.25)
        self.assertTrue(4500 < stats["precision_false"]["undefined_draws"] < 5500)
        empty = e.intervals(rows, np.zeros(12), a)["precision_false"]
        self.assertIsNone(empty["estimate"])
        self.assertIsNone(empty["interval"])
        self.assertEqual(empty["undefined_draws"], e.DRAWS)
