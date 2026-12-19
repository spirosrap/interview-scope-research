import unittest

from astra_pairs import normalize, summarize


def call(a, guess='A'):
    return dict(usable=a is not None, pick=guess if a in (None, 50) else 'A' if a > 50 else 'B',
                weightA=a, tokens=dict(input=3, output=2, reasoning=1))


def row(target, scores, text=(50, 50), single=(50, 50), group='same_issue'):
    return dict(target=target, group=group, single=single,
                video=[call(s) for s in scores], text=[call(s) for s in text])


class PairTest(unittest.TestCase):
    def test_reverse_is_a_repeated_measurement(self):
        s = summarize([row(0, (70, 35), (45, 65), (65, 30)),
                       row(1, (35, 70), (30, 75), (45, 45), 'different_claims')])
        self.assertEqual(s['speakers'], 2)
        self.assertEqual(s['video']['stable_correct'], 2)
        self.assertEqual(s['video']['mean_weight_on_contradicted'], 67.5)
        self.assertEqual(s['fixed_a_correct'], [1, 1])
        self.assertEqual(s['video']['tokens']['total'], 20)
        self.assertEqual(s['text']['stable_wrong'], 1)
        self.assertEqual(s['text']['supported_false_alarms'], 1)
        self.assertEqual(s['text']['contradicted_misses'], 1)
        self.assertEqual(s['comparison']['only_video_stably_correct'], 1)
        self.assertEqual(s['prior_ranking'], dict(correct=1, wrong=0, tied=1))

    def test_fixed_position_fails_reversal(self):
        s = summarize([row(0, (60, 60)), row(1, (30, 30))])['video']
        self.assertEqual(s['flipped'], 2)
        self.assertEqual(s['same_forced_choice'], 0)
        self.assertIsNone(s['accuracy_on_stable'])
        self.assertEqual(s['undecided_per_label'], 2)

    def test_lucky_tiebreak_does_not_count_as_stable(self):
        s = summarize([row(0, (50, 25), (75, 49))])
        self.assertEqual(s['video']['forced_both_correct'], 1)
        self.assertEqual(s['video']['tied'], 1)
        self.assertEqual(s['video']['stable_correct'], 0)
        self.assertEqual(s['comparison']['only_text_stably_correct'], 1)

    def test_incomplete_pair(self):
        s = summarize([row(1, (None, 60))])
        self.assertEqual(s['video']['unusable'], 1)
        self.assertEqual(s['video']['original']['usable'], 0)
        self.assertEqual(s['video']['reversed']['correct'], 1)
        self.assertEqual(s['comparison']['usable_in_both'], 0)
        self.assertEqual(s['video']['undecided_per_label'], 0)

    def test_validation(self):
        for bad in (-1, 101, 50.5, True):
            with self.assertRaises(ValueError):
                normalize(call(bad), 1, 0)
        with self.assertRaises(ValueError):
            normalize(dict(call(75), pick='B'), 0, 0)
        with self.assertRaises(ValueError):
            summarize([row(0, (80,))])
        with self.assertRaises(ValueError):
            summarize([row(2, (50, 50))])

    def test_game_comparison_keeps_the_original_order_baseline_separate(self):
        from astra_pairs import games
        rows = [dict(target=0, later_index=1, group='later', video=[call(75), call(30)]),
                dict(target=1, later_index=1, group='earlier', video=[call(90), call(25)])]
        stats = games(rows)
        self.assertEqual(stats['groups']['later']['stable_correct'], 1)
        self.assertEqual(stats['groups']['earlier']['stable_wrong'], 1)
        self.assertEqual(stats['later_in_source_correct'], 1)
        self.assertEqual(stats['fixed_a_correct'], [1, 1])
        with self.assertRaises(ValueError):
            games([dict(rows[0], later_index=3)])
