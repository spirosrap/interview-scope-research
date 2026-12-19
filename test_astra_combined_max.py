import unittest

from astra_combined_max import group, summarize


def call(value, status='ok'):
    return dict(status=status, pick='A' if value >= 50 else 'B', weightA=value,
                elapsed_ms=1400, input=10, output=30, reasoning=20, frames=9,
                audio=True, deleted=True)


def row(player, medium=(50, 50), high=(75, 40), lang='en', target=0, cohort='game'):
    return dict(player=player, production=player, cohort=cohort, language=lang, target=target,
                medium=list(map(call, medium)), max=list(map(call, high)))


class CombinedMaxTest(unittest.TestCase):
    def test_target_reversal_and_changed_denominators(self):
        rows = [row('a', (60, 25), (41, 62)), row('b', (85, 25), (45, 80), target=1),
                row('c', (67, 55)), row('d', high=(50, 45))]
        g = group(rows)
        self.assertEqual(g['comparison']['shared'], 4)
        self.assertEqual(g['comparison']['gains'], 2)
        self.assertEqual(g['comparison']['losses'], 1)
        self.assertEqual(g['stable_in_both'], dict(players=2, both_correct=0, both_wrong=0,
                                                  medium_only_correct=1, max_only_correct=1))
        self.assertEqual(g['results']['medium']['flipped'], 1)
        self.assertEqual(g['results']['max']['tied'], 1)
        self.assertEqual(g['results']['max']['false_alarms'], 1)
        self.assertEqual(g['results']['max']['misses'], 1)
        self.assertEqual(g['results']['max']['stable_coverage'], .75)
        self.assertEqual(g['results']['medium']['forced_correct'], 4)

    def test_technical_and_transcription(self):
        a, b = row('a'), row('b')
        a['medium'][0]['status'] = 'quote'
        b['max'][1] = dict(call(40, 'technical'), audio=False, frames=0)
        g = group([a, b])
        self.assertEqual(g['comparison']['shared'], 0)
        self.assertEqual(g['comparison']['gains'], 0)
        self.assertIsNone(g['shared']['medium']['stable_accuracy'])
        self.assertIsNone(g['comparison']['candidate_mse'])
        self.assertEqual(g['including_questionable_quotes']['medium']['tied'], 2)
        self.assertEqual(g['including_questionable_quotes']['max']['unusable'], 1)

    def test_error_usage_and_anonymity(self):
        rows = [row('secret_a'), row('secret_b'), row('secret_c', lang='de'),
                row('secret_d', cohort='archive'), row('secret_e', cohort='archive')]
        rows[-1]['max'][1]['output'] = 4097
        s = summarize(rows)
        self.assertEqual(s['games']['players'], 2)
        self.assertEqual(s['archive']['players'], 2)
        self.assertEqual(s['withheld_games'], 1)
        self.assertEqual(list(s['languages']), ['en'])
        self.assertNotIn('secret', str(s))
        self.assertEqual(s['usage']['max']['above_medium_ceiling'], 1)
        self.assertEqual(s['usage']['max']['deleted'], 10)
        self.assertEqual(s['usage']['medium']['total'], 400)
        self.assertEqual(s['games']['comparison']['control_mse'], .25)
        self.assertEqual(s['games']['comparison']['candidate_mse'], .11125)
        self.assertEqual(s['games']['comparison']['net_range_omitting_production'], [1, 1])
        self.assertFalse(s['max_passes'])

    def test_robustness_by_production(self):
        rows = [row(lang + str(i), lang=lang) for lang in ['en', 'fr', 'pt'] for i in range(2)]
        self.assertTrue(summarize(rows)['max_passes'])
        rows[0]['production'] = rows[1]['production']
        self.assertFalse(summarize(rows)['max_passes'])

    def test_bad_inputs_fail(self):
        a = row('a')
        for rows in ([], [a, a], [dict(a, target=True)], [dict(a, max=[call(55)])]):
            with self.assertRaises(ValueError):
                summarize(rows)
        for bad in (dict(audio=False), dict(frames=0), dict(reasoning=40), dict(weightA=140),
                    dict(status='bad'), dict(pick='B'), dict(deleted=1)):
            r = row('b')
            r['max'][0].update(bad)
            with self.assertRaises(ValueError):
                summarize([r])


if __name__ == '__main__':
    unittest.main()
