"""Aggregate paired High responses with frozen local Astra V3 adjustments.

Private input uses the astra_combined_max metadata plus high, points and
available (two entries per field, in playback order). Optional corrected
is the same three fields for corrected cues. Only emit aggregate statistics.
"""
from collections import Counter
import json
import sys

from astra_combined_max import score_pair, STABLE
from astra_transfer import report

ARMS = ('high', 'v3', 'reversed', 'audio')


def records(data, arm):
    high, points, available = (data[k] for k in ('high', 'points', 'available'))
    if any(len(x) != 2 for x in (high, points, available)) or arm not in ARMS:
        raise ValueError('expected a known method and both orders')
    result = []
    for h, p, valid in zip(high, points, available):
        if type(p) is not int or abs(p) > 10 or type(valid) is not bool or (not valid and p):
            raise ValueError('invalid adjustment')
        if h['status'] == 'technical' or arm == 'high':
            result.append(h)
            continue
        start = 50 if arm == 'audio' else h['weightA']
        w = max(0, min(100, start + (-p if arm == 'reversed' else p)))
        # An exact tie remains undecided. Preserve the original forced guess
        # in adjusted comparisons. Audio alone has no forced estimate.
        pick = ('A' if w > 50 else 'B') if w != 50 else h['pick']
        result.append(dict(h, weightA=w, pick=pick))
    return result


def group(rows, corrected=False, disputed=False):
    if not rows:
        raise ValueError('empty group')
    outcomes, valid, shifts = [], 0, 0
    for r in rows:
        d = r.get('corrected', r) if corrected else r
        pair = {arm: score_pair(records(d, arm), r['target'], disputed) for arm in ARMS}
        if pair['high']['loss'] is not None:
            valid += int(all(d['available']))
            shifts += int(any(d['points']))
        outcomes.append(pair)
    counts = {a: report([s[a] for s in outcomes]) for a in ARMS}
    for k in ('forced_correct', 'forced_accuracy'):
        del counts['audio'][k]
    common = Counter((s['high']['outcome'], s['v3']['outcome']) for s in outcomes
                     if all(s[a]['outcome'] in STABLE for a in ('high', 'v3')))
    b, v = counts['high'], counts['v3']
    n, m = (x['correct'] + x['wrong'] for x in (b, v))
    return dict(players=len(rows), productions=len({r['production'] for r in rows}),
                results=counts, usable_profiles_in_both=valid, shifted_pairs=shifts,
                both_decided=dict(count=sum(common.values()), both_right=common['correct', 'correct'],
                                  both_wrong=common['wrong', 'wrong'],
                                  rescued=common['wrong', 'correct'], lost=common['correct', 'wrong']),
                improved=bool(n and m >= n and v['correct'] > b['correct']
                              and v['correct'] * n > b['correct'] * m),
                meets_target={a: (x['correct'] + x['wrong']) * 5 >= 4 * len(rows)
                              and x['correct'] >= 9 * x['wrong'] for a, x in counts.items()})


def summarize(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('one row per player required')
    seen = set()
    for r in rows:
        if (r['cohort'] not in ('original', 'later', 'archive', 'new')
                or not all(r[k] for k in ('production', 'player', 'language'))
                or type(r['target']) is not int or r['target'] not in (0, 1)
                or ('corrected' in r and r['cohort'] != 'original')
                or (r['cohort'] == 'archive' and any(r['available']))):
            raise ValueError('invalid metadata or unexpected correction')
        if r['cohort'] != 'new':
            seen.add(r['production'])
        group([r])
        if 'corrected' in r:
            group([r], True)
    if any(r['production'] in seen for r in rows if r['cohort'] == 'new'):
        raise ValueError('production overlap')
    sizes = Counter((r['cohort'], r['language']) for r in rows)
    out = {}
    for cohort in ('original', 'later', 'archive', 'new'):
        public = [r for r in rows if r['cohort'] == cohort and sizes[cohort, r['language']] >= 2]
        if not public:
            continue
        block = dict(primary=group(public), including_disputed=group(public, disputed=True))
        if cohort == 'original':
            block['corrected'] = group(public, True)
        if cohort != 'archive':
            block['languages'] = {k: group([r for r in public if r['language'] == k])
                                  for k in sorted({r['language'] for r in public})}
        out[cohort] = block
    return out


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as f:
        print(json.dumps(summarize(json.load(f)), indent=2))
