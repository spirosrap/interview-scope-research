"""Retrospective accuracy and coverage checks on matched game speakers.

Input files use the private astra_levels and astra_channels schemas.
All choices are made in original option coordinates before checking labels.
"""
from collections import Counter
import json
import sys

from astra_levels import LEVELS
from astra_pairs import normalize
from astra_transfer import ratio

MINIMUMS = (51, 55, 60, 65, 70, 75, 80, 85, 90)
RULES = {
    'all_four': (LEVELS, 4),
    'three_or_more': (LEVELS, 3),
    'high_words': (('high', 'words'), 2),
    'high_behavior': (('high', 'behavior'), 2),
    'high_words_behavior': (('high', 'words', 'behavior'), 3),
}


def preference(pair):
    """Return original option and weaker weight, or no vote for this pair."""
    if len(pair) != 2 or any(r['status'] not in ('ok', 'quote', 'technical') for r in pair):
        raise ValueError('expected two reviewed records')
    # Fix target=0 to express both weights on the original first option.
    calls = [normalize(dict(r, usable=r['status'] == 'ok'), 0, order)
             for order, r in enumerate(pair)]
    if None in calls:
        return None, 0
    lo, hi = sorted(c[1] for c in calls)
    if lo > 50:
        return 0, lo
    if hi < 50:
        return 1, 100 - hi
    return None, 0


def votes(prefs, modes, needed):
    counts = Counter(prefs[m][0] for m in modes)
    return next((k for k in (0, 1) if counts[k] >= needed), None)


def evaluate(data, choose):
    correct = wrong = 0
    for prefs, label in data:
        pick = choose(prefs)
        if pick is not None:
            correct += pick == label
            wrong += pick != label
    n = correct + wrong
    return dict(correct=correct, wrong=wrong, false_alarms=wrong, misses=wrong,
                decided=n, skipped=len(data) - n, coverage=ratio(n, len(data)),
                accuracy=ratio(correct, n))


def matched(levels, channels):
    previous = {c['player']: c for c in channels}
    if (not levels or len(levels) != len(channels) or len(previous) != len(levels)
            or {r['player'] for r in levels} != set(previous)):
        raise ValueError('need one record per speaker in both inputs')
    out = []
    for r in levels:
        c = previous[r['player']]
        keys = ('target', 'cohort', 'language', 'production')
        if (any(r[k] != c[k] for k in keys)
                or any(type(row['target']) is not int or row['target'] not in (0, 1)
                       for row in (r, c))
                or not all(r[k] for k in ('player', 'language', 'production'))
                or r['cohort'] not in ('game', 'archive')):
            raise ValueError('invalid or mismatched metadata')
        if r['cohort'] == 'game':
            prefs = {e: preference(r[e]) for e in LEVELS}
            prefs.update({m: preference(c[m]) for m in ('words', 'behavior')})
            out.append((r['language'], prefs, r['target']))
    return out


def group(data):
    def threshold(mode, cutoff):
        return evaluate(data, lambda p: p[mode][0] if p[mode][1] >= cutoff else None)

    tables = {m: {str(k): threshold(m, k) for k in MINIMUMS} for m in LEVELS}
    agreement = {rule: evaluate(data, lambda p: votes(p, modes, n))
                 for rule, (modes, n) in RULES.items()}
    # Diagnostic only. A perfect selector would need the hidden answer key.
    available = sum(any(p[m][0] == y for m in LEVELS) for p, y in data)
    return dict(players=len(data), thresholds=tables, agreement=agreement,
                any_stable_correct=available, no_stable_correct=len(data) - available)


def summarize(levels, channels):
    games = matched(levels, channels)
    sizes = Counter(lang for lang, _, _ in games)
    return group([(p, y) for lang, p, y in games if sizes[lang] > 1])


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as a, open(sys.argv[2], encoding='utf8') as b:
        print(json.dumps(summarize(json.load(a), json.load(b)), indent=2))
