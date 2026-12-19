"""Synthetic tests for chronological enrollment and independent dialogue transfer."""

import unittest

import numpy as np

import dialogue as d
from dialogue_source import annotations
from test_extension import demo


def dialogue():
    out = []
    for g in (1, 2, 3):
        for i, y in enumerate((1, 1, 0, 1, 0, 1)):
            out.append(
                {
                    "group": g,
                    "part": 1 if i < 4 else 2,
                    "turn": 1 if i < 4 else 2,
                    "start": i % 4 * 2,
                    "end": i % 4 * 2 + 1,
                    "y": y,
                    "q": {"matched": True, "visible": 3, "pose": 3, "face": 8},
                }
            )
    return out


class DialogueTest(unittest.TestCase):
    def test_source_filter(self):
        def release(overlap, coverage, role="Guest"):
            times = [0, 1000, overlap, coverage]
            clock = "".join(
                f'<TIME_SLOT TIME_SLOT_ID="{k}" TIME_VALUE="{v}"/>'
                for k, v in enumerate(times)
            )

            def tier(name, end, content):
                return (
                    f'<TIER TIER_ID="{name}"><ALIGNABLE_ANNOTATION TIME_SLOT_REF1="0" TIME_SLOT_REF2="{end}">'
                    f"<ANNOTATION_VALUE>{content}</ANNOTATION_VALUE></ALIGNABLE_ANNOTATION></TIER>"
                )

            return (
                "<root>"
                + clock
                + tier("Describer_Object", 1, role)
                + tier("Guest_verbal", 1, "example")
                + tier("Host_verbal", 2, "other")
                + tier("Veracity_description", 3, "lie")
                + "</root>"
            )

        self.assertEqual(list(annotations(release(250, 800))), [[(0, 1000, 1)]])
        self.assertEqual(list(annotations(release(251, 800))), [[]])
        self.assertEqual(list(annotations(release(250, 799))), [[]])
        self.assertEqual(list(annotations(release(250, 800, "Host"))), [])

    def test_order_and_distinct_turn(self):
        rows, refs, later, audit = d.enrollment(dialogue()[::-1], True, True)
        self.assertEqual(audit["reserved"], 6)
        self.assertEqual(audit["discarded_before_cutoff"], 3)
        self.assertEqual(len(rows), 9)
        self.assertEqual(later.sum(), 6)
        for r in rows:
            pair = refs[r["group"]]
            self.assertEqual({e["round"] for e in pair}, {1, 3})
            self.assertTrue(all(e["round"] < r["round"] for e in pair))

    def test_reference_must_pass_checks(self):
        raw = dialogue()
        raw[0]["q"]["face"] = 7
        raw[2]["q"]["matched"] = False
        raw[4]["q"]["visible"] = 2
        tr, refs, _, audit = d.enrollment(raw, True, True)
        self.assertEqual(len(tr), 6)
        self.assertNotIn(1, refs)
        self.assertEqual(audit["without_both_references"], 1)
        self.assertEqual(len(d.enrollment(raw, True, False)[0]), 8)
        self.assertEqual(len(d.enrollment(raw, False, True)[0]), 7)

    def test_duplicates_and_suppression(self):
        data = dialogue()
        with self.assertRaises(ValueError):
            d.enrollment(data + [data[0]], True, False)
        rows, _, _, _ = d.enrollment(data[:6], True, True)
        self.assertIsNone(d.evaluate(rows, {}, np.ones(len(rows), bool)))

    def test_full_transfer_and_reordering(self):
        old, extra = demo()
        data = dialogue()
        for r, ex in zip(data, extra, strict=False):
            r["x"] = {**old[0]["x"], **ex["x"]}
        a = d.run(old, data)
        b = d.run(old, data[::-1])
        for key in a:
            self.assertNotIn("fifths", a[key]["all_later"]["models"]["personalized"])
            self.assertEqual(a[key]["all_later"]["answers"], 9)
            self.assertEqual(a[key]["later_turns"]["answers"], 6)
            self.assertEqual(
                a[key]["all_later"]["models"], b[key]["all_later"]["models"]
            )
            self.assertEqual(a[key]["all_later"]["models"]["constant"]["brier"], 0.25)
