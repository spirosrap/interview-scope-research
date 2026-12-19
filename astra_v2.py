"""Aggregate a private V2 comparison after independent quote and media review.

Use the astra_combined_max row schema with arms base and v2. Cohorts are
game, archive or new. For a matched cue correction supply corrected with
both replacement arms. Never publish the input table.
"""
from collections import Counter
import json
from statistics import mean
import sys

from astra_combined_max import STABLE, score_pair
from astra_transfer import report

ARMS = ('base', 'v2')


def score(row, arm, corrected=False, include=False):
    table = row.get('corrected', row) if corrected else row
    return score_pair(table[arm], row['target'], include)


def group(rows, corrected=False):
    pairs = [{arm: score(r, arm, corrected) for arm in ARMS} for r in rows]
    shared = [p for p in pairs if all(p[a]['loss'] is not None for a in ARMS)]
    common = [p for p in shared if all(p[a]['outcome'] in STABLE for a in ARMS)]

    def totals(data):
        return {a: report([p[a] for p in data]) for a in ARMS}

    prior = totals(pairs)
    return dict(players=len(rows), productions=len({r['production'] for r in rows}),
                results=prior, shared=totals(shared), both_decided=totals(common),
                shared_count=len(shared), both_count=len(common),
                including_disputed={a: report([score(r, a, corrected, True) for r in rows])
                                    for a in ARMS},
                meets_target={a: bool(rows and
                                      (prior[a]['correct'] + prior[a]['wrong']) * 5 >= 4 * len(rows)
                                      and prior[a]['correct'] >= 9 * prior[a]['wrong'])
                              for a in ARMS})


def choices(rows):
    for row in rows:
        s = score(row, 'v2', True)
        if s['outcome'] in STABLE:
            weights = [max(w, 100 - w) for _, w in s['calls']]
            yield int(min(weights) >= 60), mean(weights) / 100, int(s['outcome'] == 'correct')


def calibration(train, test):
    """Fit only on stable returning decisions. Never use test data for tuning."""
    if any({r[k] for r in train} & {r[k] for r in test} for k in ('production', 'player')):
        raise ValueError('overlap between development and test')
    fit = list(choices(train))
    rates = [(1 + sum(y for b, _, y in fit if b == band)) /
             (2 + sum(b == band for b, _, _ in fit)) for band in (0, 1)]
    held = list(choices(test))
    return dict(train=len(fit), decided=len(held),
                rates=[round(p, 5) for p in rates],
                raw=round(mean((w - y) ** 2 for _, w, y in held), 5) if held else None,
                smoothed=round(mean((rates[b] - y) ** 2 for b, _, y in held), 5) if held else None)


def summarize(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('expected distinct speakers')
    for r in rows:
        if (r['cohort'] not in ('game', 'archive', 'new')
                or not all(r[k] for k in ('language', 'player', 'production'))
                or type(r['target']) is not int or r['target'] not in (0, 1)
                or ('corrected' in r and (r['cohort'] != 'game'
                                          or set(r['corrected']) != set(ARMS)))):
            raise ValueError('invalid row or correction')
        for a in ARMS:
            score(r, a)
            score(r, a, True)
    sizes = Counter((r['cohort'], r['language']) for r in rows)

    def population(cohort):
        return [r for r in rows if r['cohort'] == cohort and sizes[cohort, r['language']] > 1]

    games, archive, fresh = map(population, ('game', 'archive', 'new'))
    if ({r['production'] for r in rows if r['cohort'] == 'new'} &
            {r['production'] for r in rows if r['cohort'] != 'new'}):
        raise ValueError('reused production')

    def languages(data):
        return {lang: group([r for r in data if r['language'] == lang])
                for lang in sorted({r['language'] for r in data})}

    return dict(original=group(games), corrected=group(games, True), archive=group(archive),
                new=group(fresh), original_languages=languages(games), new_languages=languages(fresh),
                calibration=calibration(games, fresh))


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as f:
        print(json.dumps(summarize(json.load(f)), indent=2))
