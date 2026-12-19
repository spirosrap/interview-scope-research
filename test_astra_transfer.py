import unittest

from astra_transfer import public_summary, summarize


def call(share):
    return dict(usable=share is not None, pick='B' if share is not None and share < 50 else 'A',
                weightA=share, input=3, output=4, deleted=True)


def pair(n, answer, base, cal, lang='en', prod=1):
    return dict(player=n, production=prod, language=lang, target=answer, later=1,
                lengths=[2, 3], base=list(map(call, base)), cal=list(map(call, cal)))


class TransferTest(unittest.TestCase):
    def test_one_count_per_player_and_balanced_orders(self):
        x = summarize([pair(1, 1, (50, 40), (35, 65)),
                       pair(2, 0, (78, 12), (70, 65), prod=2)])
        s = x['languages']['en']
        self.assertEqual(s['players'], 2)
        self.assertEqual(s['base']['correct'], 1)
        self.assertEqual(s['cal']['correct'], 1)
        self.assertEqual(s['base']['tied'], 1)
        self.assertEqual(s['cal']['flipped'], 1)
        self.assertEqual(s['paired']['stable_gains'], 1)
        self.assertEqual(s['paired']['stable_losses'], 1)
        self.assertEqual(s['leave_one_production_out_net_stable'], [-1, 1])
        self.assertEqual(x['usage']['base']['requests'], 4)
        self.assertEqual(x['usage']['cal']['deletions'], 4)

    def test_unavailable_comparison_is_not_a_gain(self):
        v = summarize([pair(1, 1, (None, 80), (10, 90))])['languages']['en']
        self.assertEqual(v['base']['unusable'], 1)
        self.assertEqual(v['base']['usable_requests'], 1)
        self.assertEqual(v['paired']['shared'], 0)
        self.assertIsNone(v['paired']['cal_mse'])
        self.assertIsNone(v['leave_one_production_out_net_stable'])

    def test_equal_weights_and_wrong_choices(self):
        v = summarize([pair(1, 1, (50, 50), (80, 20))])['languages']['en']
        self.assertEqual(v['base']['neutral_requests'], 2)
        self.assertIsNone(v['base']['stable_accuracy'])
        self.assertEqual(v['base']['forced_correct'], 1)
        self.assertEqual(v['cal']['wrong'], 1)
        self.assertEqual(v['cal']['misses'], 1)
        self.assertEqual(v['cal']['false_alarms'], 1)
        self.assertEqual(v['paired']['base_mse'], 0.25)
        self.assertEqual(v['paired']['cal_mse'], 0.64)

    def test_language_and_duration_controls(self):
        a = pair(1, 1, (45, 51), (40, 90))
        b = pair(2, 0, (45, 65), (70, 75), lang='fr')
        b['lengths'] = [4, 4]
        v = summarize([a, b])['languages']
        self.assertEqual(v['en']['controls']['longer'], 1)
        self.assertEqual(v['fr']['controls']['shorter'], 0.5)
        self.assertEqual(v['fr']['controls']['later_in_source'], 0)
        self.assertEqual(v['fr']['controls']['first_in_each_order'], [1, 0])

    def test_reject_reused_players_and_invalid_or_unpaired_calls(self):
        r = pair(1, 0, (55, 46), (50, 50))
        for rows in ([], [r, r], [dict(r, target=2)], [dict(r, lengths=[0, 1])],
                     [dict(r, cal=[call(56)])], [dict(r, base=[call(101), call(50)])]):
            with self.assertRaises(ValueError):
                summarize(rows)

    def test_public_output_omits_singletons_and_identifiers(self):
        a = pair('fake_1', 1, (45, 55), (40, 90))
        b = pair('fake_2', 1, (45, 65), (40, 90))
        c = pair('fake_3', 1, (45, 65), (40, 90), lang='de')
        out = public_summary([a, b, c])
        self.assertEqual(out['withheld_singletons'], 1)
        self.assertEqual(list(out['languages']), ['en'])
        self.assertNotIn('fake_', str(out))
        self.assertEqual(out['usage']['cal']['requests'], 6)
