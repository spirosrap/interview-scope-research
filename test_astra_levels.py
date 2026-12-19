import unittest

from astra_levels import LEVELS, group, leaders, summarize


def pair(a, b):
    return [dict(status='ok', pick='A' if w >= 50 else 'B', weightA=w,
                 input=10, output=20, reasoning=9, elapsed_ms=1200,
                 frames=5, audio=True, deleted=True) for w in (a, b)]


def player(key, language='en', cohort='game', target=0):
    return dict(player=key, production=key, language=language, cohort=cohort, target=target,
                medium=pair(51, 51), high=pair(70, 40), xhigh=pair(30, 60), max=pair(50, 50))


class LevelsTest(unittest.TestCase):
    def test_ranking_ignores_unresolved_and_keeps_exact_ties(self):
        def counts(a, b):
            return dict(correct=a, wrong=b)
        self.assertEqual(leaders({'a': counts(0, 0)}), [])
        self.assertEqual(leaders({'a': counts(0, 0), 'b': counts(0, 1)}), ['b'])
        self.assertEqual(leaders({'a': counts(2, 1), 'b': counts(4, 2)}), ['a', 'b'])
        self.assertEqual(leaders({'a': counts(10000, 1), 'b': counts(10001, 1)}), ['b'])

    def test_different_denominators(self):
        a, b, c = player('a'), player('b', target=1), player('c')
        a.update(medium=pair(66, 40), max=pair(20, 80))
        b['high'][1]['status'] = 'quote'
        c['max'][1] = dict(c['max'][1], status='technical', frames=0, audio=False)
        g = group([a, b, c])
        self.assertEqual(g['shared_players'], 1)
        self.assertEqual(g['stable_players'], 1)
        self.assertEqual(g['stable_leaders'], ['medium', 'high'])
        self.assertEqual(g['results']['medium']['flipped'], 2)
        self.assertEqual(g['results']['max']['tied'], 1)
        self.assertEqual(g['results']['high']['stable_coverage'], .6667)
        self.assertEqual(g['results']['xhigh']['false_alarms'], 2)
        self.assertEqual(g['results']['xhigh']['misses'], 2)
        self.assertEqual(g['including_questionable_quotes']['high']['wrong'], 1)
        self.assertEqual(g['including_questionable_quotes']['max']['unusable'], 1)
        self.assertEqual(g['contrasts']['high_vs_medium']['shared'], 2)
        self.assertEqual(g['contrasts']['high_vs_max']['shared'], 1)
        self.assertEqual(g['contrasts']['xhigh_vs_medium']['shared'], 3)

    def test_both_orders_and_zero_stable_intersection(self):
        s = group([player('one'), player('two', target=1)])
        self.assertEqual(s['stable_players'], 0)
        self.assertEqual(s['stable_leaders'], [])
        self.assertEqual(s['leaders'], ['high', 'xhigh'])
        self.assertEqual(s['results']['max']['mse_complete_pairs'], .25)
        self.assertEqual(s['results']['medium']['forced_correct'], 2)
        self.assertEqual(s['results']['high']['neutral_requests'], 0)

    def test_no_leakage_and_aggregate_usage(self):
        rows = [player('secret1'), player('secret2'), player('secret3', 'de'),
                player('secret4', cohort='archive'), player('secret5', cohort='archive')]
        rows[2]['xhigh'][1]['output'] = 4200
        out = summarize(rows)
        self.assertEqual(out['usage']['xhigh']['above_medium_ceiling'], 1)
        self.assertEqual(out['usage']['medium']['total'], 300)
        self.assertEqual(out['games']['players'], 2)
        self.assertEqual(out['archive']['players'], 2)
        self.assertNotIn('secret', str(out))
        self.assertEqual(out['withheld_games'], 1)
        self.assertEqual(list(out['languages']), ['en'])
        for m in LEVELS:
            self.assertEqual(out['usage'][m]['deleted'], 10)

    def test_each_language_and_production_required(self):
        rows = [player(k + str(i), k) for k in ('en', 'pt', 'fr') for i in range(2)]
        self.assertTrue(summarize(rows)['transfer_checks']['high_vs_max'])
        rows[0]['production'] = rows[1]['production']
        self.assertFalse(summarize(rows)['transfer_checks']['high_vs_max'])

    def test_reject_invalid_or_incomplete_rows(self):
        a = player('a')
        for rows in ([], [a, a], [dict(a, target=True)], [dict(a, high=[a['high'][0]])],
                     [dict(a, xhigh=pair(101, 0))], [dict(a, cohort='other')]):
            with self.assertRaises(ValueError):
                summarize(rows)


if __name__ == '__main__':
    unittest.main()
