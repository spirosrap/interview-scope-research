"""Compare paired game decisions, with or without earlier examples, by language.

Input is a private list of rows. Each player occurs once. Required fields are
language, production, player, target (0 or 1 in original presentation order),
later (index of the later statement in the source), lengths (one per target),
and base and cal (two records each in original then reversed order). Each
record has usable, pick, weightA, input, output and deleted. No media required.
"""
from collections import Counter
from itertools import groupby
import json
from statistics import mean
import sys

from astra_pairs import normalize, result

MODES = ('base', 'cal')
OUTCOMES = ('correct', 'wrong', 'tied', 'flipped', 'unusable')


def ratio(a, b):
    return round(a / b, 4) if b else None


def average(values):
    x = list(values)
    return round(mean(x), 5) if x else None


def check(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('need exactly one row per player')
    for r in rows:
        if (not r['language'] or not r['production'] or not r['player']
                or any(type(r[k]) is not int or r[k] not in (0, 1) for k in ('target', 'later'))
                or len(r['lengths']) != 2 or not all(0 < d < 120 for d in r['lengths'])):
            raise ValueError('invalid pair metadata')
        for m in MODES:
            if len(r[m]) != 2:
                raise ValueError('expect both presentations')
            for o, rec in enumerate(r[m]):
                if type(rec['usable']) is not bool or type(rec['deleted']) is not bool:
                    raise ValueError('flags must be boolean')
                if any(type(rec[k]) is not int or rec[k] < 0 for k in ('input', 'output')):
                    raise ValueError('invalid token count')
                normalize(rec, r['target'], o)


def assess(pair, target):
    align = [normalize(rec, target, o) for o, rec in enumerate(pair)]
    loss = None if None in align else mean((1 - x[1] / 100) ** 2 for x in align)
    return dict(outcome=result(align), loss=loss, calls=align)


def report(scored):
    c = Counter(s['outcome'] for s in scored)
    stable = c['correct'] + c['wrong']
    calls = [x for s in scored for x in s['calls'] if x is not None]
    return {
        **{k: c[k] for k in OUTCOMES},
        'stable_coverage': ratio(stable, len(scored)),
        'stable_accuracy': ratio(c['correct'], stable),
        'false_alarms': c['wrong'], 'misses': c['wrong'],
        'undecided_per_label': c['tied'] + c['flipped'],
        'usable_requests': len(calls), 'forced_correct': sum(x[0] for x in calls),
        'forced_accuracy': ratio(sum(x[0] for x in calls), len(calls)),
        'neutral_requests': sum(x[1] == 50 for x in calls),
        'mse_complete_pairs': average(s['loss'] for s in scored if s['loss'] is not None),
    }


def contrast(pairs):
    return {
        'shared': len(pairs),
        'stable_gains': sum(b['outcome'] != 'correct' and c['outcome'] == 'correct' for b, c in pairs),
        'stable_losses': sum(b['outcome'] == 'correct' and c['outcome'] != 'correct' for b, c in pairs),
        'base_mse': average(b['loss'] for b, _ in pairs),
        'cal_mse': average(c['loss'] for _, c in pairs),
        'forced_gains': sum(not x[0] and y[0] for b, c in pairs for x, y in zip(b['calls'], c['calls'])),
        'forced_losses': sum(x[0] and not y[0] for b, c in pairs for x, y in zip(b['calls'], c['calls'])),
    }


def language(rows):
    scores = {m: [assess(r[m], r['target']) for r in rows] for m in MODES}
    shared = [(r['production'], (b, c)) for r, b, c in zip(rows, scores['base'], scores['cal'])
              if b['loss'] is not None and c['loss'] is not None]
    comps = contrast([t for _, t in shared])
    prods = set(r['production'] for r in rows)
    changes = []
    for omit in prods:
        rest = [t for p, t in shared if p != omit]
        if rest:
            other = contrast(rest)
            changes.append(other['stable_gains'] - other['stable_losses'])
    first = sum(r['target'] == 0 for r in rows)
    longer = 0
    for r in rows:
        a, b = r['lengths']
        longer += 0.5 if a == b else int((b > a) == r['target'])
    return {
        'players': len(rows), 'productions': len(prods),
        **{mode: report(scores[mode]) for mode in MODES}, 'paired': comps,
        'leave_one_production_out_net_stable': [min(changes), max(changes)] if changes else None,
        'controls': dict(first_in_each_order=[first, len(rows) - first],
                         later_in_source=sum(r['later'] == r['target'] for r in rows),
                         longer=longer, shorter=len(rows) - longer)
    }


def summarize(rows):
    check(rows)
    langs = {k: language(list(xs)) for k, xs in groupby(sorted(rows, key=lambda r: r['language']),
                                                       key=lambda r: r['language'])}
    use = {}
    for mode in MODES:
        recs = [rec for r in rows for rec in r[mode]]
        use[mode] = dict(requests=len(recs), deletions=sum(r['deleted'] for r in recs),
                         **{k: sum(r[k] for r in recs) for k in ('input', 'output')})
    return dict(languages=langs, usage=use)


def public_summary(rows):
    """Withhold individual results in languages represented by one player."""
    report = summarize(rows)
    sizes = {k: v['players'] for k, v in report['languages'].items()}
    report['languages'] = {k: v for k, v in report['languages'].items() if sizes[k] > 1}
    report['withheld_singletons'] = sum(n == 1 for n in sizes.values())
    return report


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as source:
        print(json.dumps(public_summary(json.load(source)), indent=2))
