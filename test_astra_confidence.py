import unittest

from astra_confidence import preference, summarize


def pair(a, b):
    return [dict(status='ok', pick='A' if w >= 50 else 'B', weightA=w) for w in (a, b)]


def row(name, target=0, lang='en'):
    return dict(player=name, production=name, language=lang, cohort='game', target=target,
                medium=pair(65, 35), high=pair(95, 30), xhigh=pair(70, 24),
                max=pair(30, 70), words=pair(35, 75), behavior=pair(85, 20))


class ConfidenceTest(unittest.TestCase):
    def test_weaker_order_in_both_directions(self):
        self.assertEqual(preference(pair(93, 35)), (0, 65))
        self.assertEqual(preference(pair(17, 61)), (1, 61))
        for p in (pair(50, 0), pair(0, 50), pair(97, 82), pair(0, 0)):
            self.assertEqual(preference(p), (None, 0))

    def test_exclusions(self):
        p = pair(90, 15)
        p[1] = dict(status='technical')
        self.assertEqual(preference(p), (None, 0))
        p[0]['status'] = 'quote'
        self.assertEqual(preference(p), (None, 0))
        with self.assertRaises(ValueError):
            preference(p[:1])
        with self.assertRaises(ValueError):
            preference(pair(101, 30))

    def test_agreement_and_exact_threshold(self):
        a, b = row('a'), row('b', 1)
        a['max'] = pair(80, 30)
        b['medium'][0]['status'] = 'quote'
        s = summarize([a, b], [b, a])
        h = s['thresholds']['high']
        self.assertEqual(h['70']['accuracy'], .5)
        self.assertEqual(h['70']['false_alarms'], 1)
        self.assertEqual(h['70']['misses'], 1)
        self.assertIsNone(h['75']['accuracy'])
        self.assertEqual(h['75']['skipped'], 2)
        votes = s['agreement']
        self.assertEqual(votes['all_four']['correct'], 1)
        self.assertEqual(votes['three_or_more']['decided'], 1)
        self.assertEqual(votes['high_words']['coverage'], 0)
        self.assertEqual(votes['high_behavior']['wrong'], 1)
        self.assertEqual(votes['high_words_behavior']['skipped'], 2)
        self.assertEqual(s['any_stable_correct'], 2)

    def test_shared_errors_and_no_vote(self):
        a, b = row('a', 1), row('b')
        a['max'] = pair(91, 9)
        for k in ('medium', 'high', 'xhigh', 'max'):
            b[k] = pair(87, 87)
        s = summarize([a, b], [a, b])
        self.assertEqual(s['no_stable_correct'], 2)
        self.assertEqual(s['agreement']['all_four']['wrong'], 1)
        self.assertEqual(s['agreement']['three_or_more']['skipped'], 1)

    def test_privacy_and_matching(self):
        a, b = row('a'), row('b', 1)
        c, d = row('secret', 0, 'extra'), dict(row('archive'), cohort='archive')
        rows = [a, b, c, d]
        self.assertEqual(summarize(rows, rows), summarize([a, b], [a, b]))
        for other in ([a, a], [a], [a, dict(b, target=0)], [a, dict(b, production='a')]):
            with self.assertRaises(ValueError):
                summarize([a, b], other)


if __name__ == '__main__':
    unittest.main()
