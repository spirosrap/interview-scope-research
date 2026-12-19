import unittest

from astra_v3 import records, group, summarize
from test_astra_levels import pair


def example(key, cohort='original', lang='en'):
    return dict(player=key, production=key, language=lang, target=0,
                cohort=cohort, high=pair(48, 52), points=[4, -4], available=[True, True])


class PersonalizedComparison(unittest.TestCase):
    def test_reversal_and_controls(self):
        a = example('a')
        g = group([a])
        self.assertEqual(g['results']['high']['wrong'], 1)
        self.assertEqual(g['results']['reversed']['wrong'], 1)
        self.assertEqual(g['results']['audio']['correct'], 1)
        self.assertEqual(g['results']['v3']['correct'], 1)
        self.assertTrue(g['improved'])
        self.assertEqual(g['both_decided']['rescued'], 1)
        a.update(high=pair(51, 49), points=[-2, 2])
        self.assertEqual(group([a])['both_decided']['lost'], 1)

    def test_abstentions_and_contradiction(self):
        r = example('a')
        s = example('b')
        r['points'][0] = 2
        s['points'][1] = 0
        g = group([r, s])
        self.assertEqual(g['results']['v3']['tied'], 1)
        self.assertEqual(g['results']['v3']['flipped'], 1)
        self.assertEqual(g['results']['high']['misses'], 2)
        self.assertEqual(g['results']['high']['false_alarms'], 2)
        self.assertFalse(g['improved'])
        self.assertFalse(g['meets_target']['v3'])

    def test_archive_and_technical(self):
        a = example('a', 'archive')
        with self.assertRaises(ValueError):
            summarize([a])
        a.update(available=[False, False], points=[0, 0])
        self.assertEqual(records(a, 'high'), records(a, 'v3'))
        a['high'][0]['status'] = 'technical'
        self.assertEqual(group([a])['results']['v3']['unusable'], 1)
        a['high'][0]['status'] = 'quote'
        self.assertEqual(group([a], disputed=True)['results']['v3']['wrong'], 1)

    def test_corrections_and_suppression(self):
        a, b = example('a'), example('b')
        a['corrected'] = dict(high=pair(96, 4), available=[True, True], points=[7, -7])
        self.assertEqual(records(a['corrected'], 'v3')[0]['weightA'], 100)
        self.assertEqual(group([a, b], True)['results']['high']['correct'], 1)
        self.assertEqual(summarize([a, b]), summarize([a, b, example('c', lang='fr')]))

    def test_validate(self):
        a, b = example('a'), example('b', 'new')
        for bad in (dict(b, production='a'), a, dict(b, points=[11, 0]),
                    dict(b, available=[False, True]), dict(b, points=[1]), dict(b, target=True)):
            with self.assertRaises(ValueError):
                summarize([a, bad])
