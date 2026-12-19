import unittest
from astra_effort import decision, summarize


def pair(label, a, b):
    data = {'label': label}
    for level, score in [('medium', a), ('max', b)]:
        data[level] = dict(effort=level, usable=score != 'failed', estimate=score,
                           input=100, output=20, reasoning=4, cached=0,
                           deleted=True, frames=10, ms=1200)
    return data


class TestEffort(unittest.TestCase):
    def test_no_calls(self):
        totals = summarize([pair('supported', None, 50)])
        self.assertIsNone(totals['medium']['accuracy'])
        self.assertIsNone(totals['paired']['max_accuracy'])
        self.assertEqual(totals['max']['coverage'], 0)
        self.assertEqual(totals['max']['abstentions']['supported'], 1)
        self.assertEqual(totals['max']['tokens']['total'], 120)

    def test_common_subset(self):
        totals = summarize([pair('supported', 90, 10), pair('contradicted', 95, 5),
                            pair('supported', None, 0), pair('contradicted', 'failed', 50)])
        self.assertEqual(totals['medium']['failed'], 1)
        self.assertEqual(totals['medium']['false_alarms'], 1)
        self.assertEqual(totals['medium']['coverage'], 2 / 3)
        self.assertEqual(totals['max']['misses'], 1)
        self.assertEqual(totals['max']['accuracy'], 2 / 3)
        self.assertEqual(totals['paired']['max_accuracy'], 0.5)
        self.assertEqual(totals['paired']['max_gains'], 1)
        self.assertEqual(totals['paired']['max_losses'], 1)

    def test_invalid(self):
        for score in (True, 103, -1, '50'):
            with self.assertRaises(ValueError):
                decision(dict(usable=True, estimate=score))
        data = pair('supported', 12, None)
        data['max']['effort'] = 'medium'
        with self.assertRaises(ValueError):
            summarize([data])
