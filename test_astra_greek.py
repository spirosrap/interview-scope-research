import unittest

import astra_greek as ag


def synthetic():
    return {
        "group": 1,
        "eligible": [True, True, False],
        "truth": 2,
        "app": [None, 74, 0],
        "v3": [0.8, 0.51, 0.3],
        "game": {"position": 1, "first": 40, "second": 30, "third": 30},
    }


class AstraStudy(unittest.TestCase):
    def test_ambiguous_and_unsupported(self):
        intervals = [0, 1, 2, 3]

        def estimate(a, b, value):
            return {"start": a, "end": b, "lyingConfidence": value}

        values = [
            estimate(0.1, 0.9, 50),
            estimate(1.2, 1.7, None),
            estimate(2.1, 2.9, 0),
        ]
        self.assertEqual(ag.align(intervals, values), [None, None, 0])
        self.assertEqual(ag.align(intervals, [estimate(0.5, 1.5, 62)]), [None] * 3)
        a = estimate(0.2, 0.9, 100)
        self.assertEqual(ag.align(intervals, [a, a]), [None] * 3)
        self.assertEqual(ag.align(intervals, [a]), [100, None, None])
        with self.assertRaises(ValueError):
            ag.align(intervals, [estimate(0.1, 0.8, 110)])

    def test_no_calls_and_no_invented_accuracy(self):
        r = synthetic()
        r.update(app=[None] * 3, game=None)
        full = ag.summary([r], False)
        for key in ("app", "forced_game"):
            self.assertEqual(full[key]["abstentions"], 3)
            self.assertIsNone(full[key]["accuracy"])
            self.assertIsNone(full[key]["paired"]["accuracy_difference"])
        self.assertEqual(ag.rounds([r])["completed_game_calls"], 0)

    def test_counts_and_pairing(self):
        r = synthetic()
        s = ag.summary([r], True)
        self.assertEqual(s["n"], 2)
        self.assertEqual(s["always_first_second_third_hits"], [0, 2, 1])
        self.assertEqual(s["v3"]["false_alarms"], 1)
        self.assertEqual(s["app"]["paired"]["v3_correct"], 1)
        self.assertEqual(s["app"]["calls"], 1)
        self.assertEqual(s["app"]["abstentions"], 1)
        self.assertEqual(s["forced_game"]["correct"], 0)
        self.assertEqual(s["forced_game"]["misses"], 1)
        self.assertEqual(s["forced_game"]["paired"]["regressed"], 1)
        self.assertEqual(ag.summary([r], False)["forced_game"]["correct"], 1)
        self.assertEqual(ag.rounds([r])["always_first_second_third_hits"], [0, 1, 0])

    def test_one_winner_per_round(self):
        r = synthetic()
        r["game"]["position"] = 2
        with self.assertRaises(ValueError):
            ag.validate(r)
        r["game"]["first"] = 35
        with self.assertRaises(ValueError):
            ag.validate(r)
        r["game"]["second"] = 35
        ag.validate(r)
        r["v3"] = [0.4, 0.8, 0.1]
        s = ag.rounds([r])
        self.assertEqual((s["forced_hits"], s["v3_highest_hits"]), (1, 1))
        self.assertEqual(s["forced_choice_counts"], [0, 1, 0])
        r["v3"] = [0.4, 0.8, 0.8]
        with self.assertRaises(ValueError):
            ag.rounds([r])

    def test_player_range(self):
        a = synthetic()
        b = {**a, "group": 2, "truth": 1}
        result = ag.summary([a, b], True)
        self.assertEqual(
            result["forced_game"]["paired"]["leave_one_player_out_range"], [-0.5, 0.5]
        )
