"""Score paired Astra combined video requests at Medium and Max.

Each private row has cohort (game/archive), language, production, player and
target (0 or 1 in original order). Medium and Max are the keys medium and max,
each holding two records in original and reversed order. Each record contains
status (ok/quote/technical), pick (A or B), weightA (integer percent), input,
output, reasoning (token counts), elapsed_ms, frames, audio and deleted. Picks
are optional on technical failures. Use only after input and effort checks.
"""
from collections import Counter
import json
from statistics import median
import sys

from astra_channels import paired, PRIMARY
from astra_transfer import assess, report

EFFORTS = ('medium', 'max')
STABLE = ('correct', 'wrong')


def score_pair(records, target, include_quotes=False):
    if len(records) != 2:
        raise ValueError('need original and reversed requests')
    calls = []
    for c in records:
        if c['status'] not in ('ok', 'quote', 'technical'):
            raise ValueError('bad review status')
        if any(type(c[k]) is not int or c[k] < 0 for k in
               ('input', 'output', 'reasoning', 'elapsed_ms', 'frames')):
            raise ValueError('invalid call metadata')
        if c['reasoning'] > c['output'] or any(type(c[k]) is not bool for k in ('audio', 'deleted')):
            raise ValueError('invalid call accounting')
        if c['status'] != 'technical' and (not c['audio'] or not c['frames']):
            raise ValueError('missing media must be marked technical')
        usable = c['status'] == 'ok' or (include_quotes and c['status'] == 'quote')
        calls.append(dict(c, usable=usable))
    return assess(calls, target)


def usage(records):
    sums = {k: sum(c[k] for c in records)
            for k in ('input', 'output', 'reasoning', 'frames', 'audio', 'deleted')}
    return dict(requests=len(records), **sums, total=sums['input'] + sums['output'],
                median_seconds=round(median(c['elapsed_ms'] for c in records) / 1000, 2),
                above_medium_ceiling=sum(c['output'] > 4096 for c in records),
                technical=sum(c['status'] == 'technical' for c in records),
                questioned_quotes=sum(c['status'] == 'quote' for c in records))


def group(rows):
    def evaluated(include_quotes):
        return [(r['production'], {e: score_pair(r[e], r['target'], include_quotes)
                                   for e in EFFORTS}) for r in rows]

    def counts(data):
        return {e: report([pair[e] for _, pair in data]) for e in EFFORTS}

    data = evaluated(False)
    shared = [(p, s) for p, s in data if all(s[e]['loss'] is not None for e in EFFORTS)]
    both = [s for _, s in shared if all(s[e]['outcome'] in STABLE for e in EFFORTS)]
    changes = Counter((s['medium']['outcome'], s['max']['outcome']) for s in both)
    return {
        'players': len(rows), 'productions': len({p for p, _ in data}),
        'results': counts(data), 'shared': counts(shared), 'comparison': paired(data, 'max', 'medium'),
        'stable_in_both': dict(players=len(both), both_correct=changes['correct', 'correct'],
                               both_wrong=changes['wrong', 'wrong'],
                               medium_only_correct=changes['correct', 'wrong'],
                               max_only_correct=changes['wrong', 'correct']),
        'including_questionable_quotes': counts(evaluated(True)),
    }


def summarize(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('need one row per distinct speaker')
    for r in rows:
        if (not all(r[k] for k in ('player', 'production', 'language'))
                or r['cohort'] not in ('game', 'archive')
                or type(r['target']) is not int or r['target'] not in (0, 1)):
            raise ValueError('invalid pair metadata')
        for e in EFFORTS:
            score_pair(r[e], r['target'], True)
    games = [r for r in rows if r['cohort'] == 'game']
    archive = [r for r in rows if r['cohort'] == 'archive']
    sizes = Counter(r['language'] for r in games)
    visible = [r for r in games if sizes[r['language']] > 1]
    languages = {k: group([r for r in visible if r['language'] == k])
                 for k in sorted(sizes) if sizes[k] > 1}
    return dict(games=group(visible), languages=languages, withheld_games=len(games) - len(visible),
                archive=group(archive) if len(archive) > 1 else None,
                max_passes=all(k in languages and languages[k]['comparison']['passes'] for k in PRIMARY),
                usage={e: usage([c for r in rows for c in r[e]]) for e in EFFORTS})


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as source:
        print(json.dumps(summarize(json.load(source)), indent=2))
