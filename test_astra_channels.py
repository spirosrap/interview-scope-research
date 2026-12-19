import unittest

import numpy as np

from astra_channels import group, prompt, summarize
from astra_tones import tones


def make_row(pid, lang='en', target=0, prod=None, cohort='game'):
    row = dict(player=pid, production=prod or pid, language=lang, target=target, cohort=cohort)
    for m, weights in [('previous', [50, 50]), ('words', [48, 47]),
                       ('behavior', [42, 55]), ('combined', [70, 45])]:
        row[m] = [dict(status='ok', pick='A' if w >= 50 else 'B', weightA=w,
                       input=500, output=90, deleted=m != 'words') for w in weights]
    return row


class ChannelTest(unittest.TestCase):
    def test_prompt_boundaries(self):
        args = dict(language='Greek', focus='left', windows=[[0, 2.5], [3.5, 5]],
                    scope=['topic1', 'topic2'], transcript=['first', 'second'])
        _, b = prompt('behavior', **args)
        _, c = prompt('combined', **args)
        _, t = prompt('words', **args)
        self.assertNotIn('topic1', b)
        self.assertNotIn('Greek', b)
        self.assertNotIn('"first"', b)
        self.assertIn('topic1', c)
        self.assertIn('"first"', t)
        self.assertNotIn('left', t)
        self.assertNotIn('2.5', t)
        with self.assertRaises(ValueError):
            prompt('combined', reference=0, **args)
        args['windows'] *= 2
        _, labeled = prompt('behavior', reference=1, **args)
        self.assertLess(labeled.index('marked true'), labeled.index('marked false'))
        self.assertEqual(labeled.count('marked'), 2)

    def test_reversal_tie_flip_and_labels(self):
        r = group([make_row('alpha'), make_row('beta', target=1)])
        self.assertEqual(r['players'], 2)
        s = r['results']
        self.assertEqual(s['previous']['tied'], 2)
        self.assertEqual(s['previous']['neutral_requests'], 4)
        self.assertEqual(s['previous']['mse_complete_pairs'], .25)
        self.assertEqual(s['words']['flipped'], 2)
        self.assertEqual(s['words']['forced_correct'], 2)
        self.assertEqual(s['behavior']['wrong'], 1)
        self.assertEqual(s['combined']['correct'], 1)
        self.assertEqual(s['combined']['misses'], 1)
        self.assertEqual(s['combined']['false_alarms'], 1)
        self.assertEqual(s['combined']['stable_accuracy'], .5)

    def test_shared_and_quote_sensitivity(self):
        r = make_row('alpha')
        r['combined'][1]['status'] = 'quote'
        r['previous'][0] = dict(status='technical', input=300, output=0, deleted=True)
        s = group([r, make_row('beta')])
        self.assertEqual(s['shared_players'], 1)
        self.assertEqual(s['results']['combined']['unusable'], 1)
        self.assertEqual(s['contrasts']['combined_vs_words']['gains'], 1)
        self.assertEqual(s['contrasts']['behavior_vs_words']['shared'], 2)
        self.assertEqual(s['including_questionable_quotes']['combined']['correct'], 2)
        self.assertEqual(s['including_questionable_quotes']['previous']['unusable'], 1)

    def test_singleton_never_in_published_counts(self):
        rows = [make_row('secret1'), make_row('secret2'), make_row('secret3', lang='de'),
                make_row('secret4', cohort='archive'), make_row('secret5', cohort='archive')]
        s = summarize(rows)
        self.assertNotIn('secret', str(s))
        self.assertEqual(s['withheld_games'], 1)
        self.assertEqual(s['games']['players'], 2)
        self.assertEqual(list(s['languages']), ['en'])
        self.assertEqual(s['archive']['players'], 2)
        self.assertEqual(s['new_usage']['words']['requests'], 6)
        self.assertEqual(s['new_usage']['behavior']['deleted'], 10)
        self.assertNotIn('previous', s['new_usage'])

    def test_transfer_rule_uses_each_control_and_each_production(self):
        rows = [make_row(lang + str(i), lang) for lang in ['en', 'pt', 'fr'] for i in range(2)]
        self.assertTrue(summarize(rows)['combined_passes'])
        rows[0]['words'] = [dict(r, deleted=False) for r in rows[0]['combined']]
        s = summarize(rows)
        self.assertFalse(s['combined_passes'])
        en = s['languages']['en']['contrasts']
        self.assertTrue(en['combined_vs_previous']['passes'])
        self.assertEqual(en['combined_vs_words']['net_range_omitting_production'], [0, 1])
        same = group([make_row('a', prod='p'), make_row('b', prod='p')])
        self.assertFalse(same['contrasts']['combined_vs_previous']['passes'])

    def test_reject_duplicates_bad_records_and_missing_orders(self):
        a = make_row('alpha')
        for rows in ([], [a, a], [dict(a, target=False)], [dict(a, words=a['words'][:1])]):
            with self.assertRaises(ValueError):
                summarize(rows)
        for bad in (dict(status='quote'), dict(pick='A'), dict(weightA=-1), dict(input=None)):
            r = make_row('player')
            r['behavior'][0].update(bad)
            with self.assertRaises(ValueError):
                summarize([r])


class ToneTest(unittest.TestCase):
    def test_tone_tracks_pitch_and_preserves_gap(self):
        def sample(hz):
            return np.rint(15000 * np.sin(2 * np.pi * hz * np.arange(16000) / 16000)).astype(np.int16)
        x = np.concatenate([sample(143), np.zeros(8000, dtype=np.int16), sample(230)])
        y = tones(x)
        self.assertEqual(y.shape, x.shape)
        self.assertFalse(y[16500:23000].any())
        for signal, expected in [(y[:16000], 143), (y[-16000:], 230)]:
            self.assertAlmostEqual(np.argmax(abs(np.fft.rfft(signal))), expected, delta=4)
        self.assertFalse(np.array_equal(y, x))

    def test_silence_and_invalid_data(self):
        self.assertFalse(tones(np.zeros(12, dtype=np.int16)).any())
        for x in (np.zeros(20), np.zeros((5, 2), dtype=np.int16), np.array([], dtype=np.int16)):
            with self.assertRaises(ValueError):
                tones(x)


if __name__ == '__main__':
    unittest.main()
