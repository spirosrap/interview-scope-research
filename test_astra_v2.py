import unittest

from astra_v2 import calibration, group, summarize
from test_astra_levels import pair


def row(k, cohort='game', language='en'):
    return dict(player=k, production=k, language=language, cohort=cohort,
                target=0, base=pair(80, 20), v2=pair(65, 45))


class V2Tests(unittest.TestCase):
    def test_comparison(self):
        a, b, c, d = map(row, 'abcd')
        b['v2'] = pair(50, 30)
        c['v2'] = pair(58, 55)
        d['v2'] = pair(14, 90)
        g = group([a, b, c, d])
        self.assertEqual(g['both_count'], 2)
        self.assertEqual(g['results']['v2']['stable_accuracy'], .5)
        self.assertEqual(g['results']['v2']['stable_coverage'], .5)
        self.assertEqual(g['results']['v2']['misses'], 1)
        self.assertEqual(g['results']['v2']['false_alarms'], 1)
        self.assertEqual(g['results']['v2']['flipped'], 1)
        self.assertEqual(g['meets_target'], {'base': True, 'v2': False})

    def test_correction_and_disputed(self):
        a, b = row('a'), row('b')
        a['v2'][1].update(status='technical', pick=None, weightA=None)
        b['v2'][0]['status'] = 'quote'
        a['corrected'] = dict(base=pair(40, 60), v2=pair(55, 44))
        r = summarize([a, b])
        self.assertEqual(r['original']['shared_count'], 0)
        self.assertEqual(r['original']['including_disputed']['v2']['correct'], 1)
        self.assertEqual(r['corrected']['results']['base']['wrong'], 1)
        self.assertEqual(r['corrected']['results']['v2']['correct'], 1)
        self.assertFalse(r['corrected']['meets_target']['v2'])

    def test_calibration_does_not_fit_test(self):
        a, b = row('a'), row('b', 'new')
        c = calibration([a], [b])
        self.assertEqual(c['rates'], [.66667, .5])
        self.assertEqual(c['raw'], .16)
        b['target'] = 1
        self.assertEqual(calibration([a], [b])['rates'], c['rates'])
        b['v2'] = pair(50, 50)
        self.assertIsNone(calibration([a], [b])['smoothed'])

    def test_exact_gate(self):
        rows = [row(str(i)) for i in range(5)]
        rows[0]['v2'] = pair(50, 50)
        self.assertTrue(group(rows)['meets_target']['v2'])
        rows[1]['v2'] = pair(50, 50)
        self.assertFalse(group(rows)['meets_target']['v2'])

    def test_exclusions_and_identifiers(self):
        a, b = row('a'), row('b')
        c = row('secret', language='other')
        self.assertEqual(summarize([a, b]), summarize([a, b, c]))
        with self.assertRaises(ValueError):
            summarize([a, a])
        with self.assertRaises(ValueError):
            summarize([a, dict(b, production='a', cohort='new')])
        with self.assertRaises(ValueError):
            summarize([dict(b, corrected={'v2': b['v2']})])


if __name__ == '__main__':
    unittest.main()
