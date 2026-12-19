import unittest
from astra_estimate import summarize


class EstimateTest(unittest.TestCase):
    def test_distinguish_neutral_unscored_and_directional(self):
        result = summarize([{'label': 'supported', 'value': n} for n in (None, 50, 15, 78)])
        self.assertEqual(result['estimates'], 3)
        self.assertEqual(result['supported']['neutral'], 1)
        self.assertEqual(result['supported']['missing'], 1)
        self.assertEqual(result['coverage'], 0.5)
        self.assertEqual(result['agreement_on_decisions'], 0.5)

    def test_no_decisions_or_invalid_percentage(self):
        for value in (None, 50):
            result = summarize([{'label': 'contradicted', 'value': value}])
            self.assertIsNone(result['agreement_on_decisions'])
        with self.assertRaises(ValueError):
            summarize([{'label': 'contradicted', 'value': 101}])
