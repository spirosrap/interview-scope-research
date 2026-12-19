"""Aggregate same-speaker pairs without exporting excerpts or individual answers.

Input is a list with one row per unique speaker: group (same_issue or
different_claims), target (contradicted index 0/1 before reversal), single
(two prior scores in original order), and video and text, each two records
in original then reversed presentation order. A record has usable, pick
(A/B), weightA, tokens (input/output/reasoning) and deleted for uploads.
Set usable only after media and target checks. Do not include identities.
"""
import json
import sys
from collections import Counter
from statistics import mean


MODES = ('video', 'text')
GROUPS = ('same_issue', 'different_claims')


def percent(n):
    if type(n) is not int or not 0 <= n <= 100:
        raise ValueError('expected an integer percentage')
    return n


def normalize(record, target, reverse):
    """Return the forced outcome and weight on the contradicted claim."""
    if not record['usable']:
        return None
    a = percent(record['weightA'])
    pick = record['pick']
    if pick not in ('A', 'B') or (a != 50 and (pick == 'A') != (a > 50)):
        raise ValueError('choice and weight disagree')
    target_is_a = target == reverse
    return (pick == 'A') == target_is_a, a if target_is_a else 100 - a


def result(both):
    if None in both:
        return 'unusable'
    (first, w1), (second, w2) = both
    if 50 in (w1, w2):
        return 'tied'
    if first != second:
        return 'flipped'
    return 'correct' if first else 'wrong'


def counts(outcomes):
    c = Counter(outcomes)
    n = len(outcomes)
    decisions = c['correct'] + c['wrong']
    return dict(pairs=n, stable_correct=c['correct'], stable_wrong=c['wrong'],
                flipped=c['flipped'], tied=c['tied'], unusable=c['unusable'],
                coverage=decisions / n if n else None,
                accuracy_on_stable=c['correct'] / decisions if decisions else None,
                supported_false_alarms=c['wrong'], contradicted_misses=c['wrong'],
                undecided_per_label=c['flipped'] + c['tied'])


def analysis(rows, mode, groups=GROUPS):
    runs = [r[mode] for r in rows]
    aligned = [[normalize(rec, row['target'], order) for order, rec in enumerate(pair)]
               for row, pair in zip(rows, runs)]
    outcomes = [result(pair) for pair in aligned]
    stats = counts(outcomes)
    stats['groups'] = {g: counts([o for r, o in zip(rows, outcomes) if r['group'] == g])
                       for g in groups}
    complete = [pair for pair in aligned if None not in pair]
    stats['both_usable'] = len(complete)
    stats['same_forced_choice'] = sum(a[0] == b[0] for a, b in complete)
    stats['forced_both_correct'] = sum(a[0] and b[0] for a, b in complete)
    stats['forced_both_wrong'] = sum(not a[0] and not b[0] for a, b in complete)
    for order, label in enumerate(('original', 'reversed')):
        calls = [pair[order] for pair in aligned if pair[order] is not None]
        stats[label] = dict(usable=len(calls), correct=sum(c for c, _ in calls),
                            chose_a=sum(p[order]['pick'] == 'A' for p in runs if p[order]['usable']),
                            guesses=sum(w == 50 for _, w in calls))
    weights = [item[1] for pair in aligned for item in pair if item is not None]
    stats['mean_weight_on_contradicted'] = round(mean(weights), 2) if weights else None
    records = [x for pair in runs for x in pair]
    stats['tokens'] = {k: sum(x['tokens'][k] for x in records)
                       for k in ('input', 'output', 'reasoning')}
    stats['tokens']['total'] = stats['tokens']['input'] + stats['tokens']['output']
    stats['deletions'] = sum(bool(x.get('deleted')) for x in records)
    return outcomes, stats


def summarize(rows):
    if not rows:
        raise ValueError('empty comparison')
    baseline = []
    for r in rows:
        if (type(r['target']) is not int or r['target'] not in (0, 1)
                or r['group'] not in GROUPS or any(len(r[m]) != 2 for m in MODES)):
            raise ValueError('invalid pair')
        a, b = map(percent, r['single'])
        baseline.append('tied' if a == b else 'correct' if int(b > a) == r['target'] else 'wrong')
    first = sum(r['target'] == 0 for r in rows)
    out = dict(speakers=len(rows), fixed_a_correct=[first, len(rows) - first],
               prior_ranking={k: baseline.count(k) for k in ('correct', 'wrong', 'tied')})
    outcomes = {}
    for mode in MODES:
        outcomes[mode], out[mode] = analysis(rows, mode)
    paired = list(zip(outcomes['video'], outcomes['text']))
    shared = [(v, t) for v, t in paired if v != 'unusable' and t != 'unusable']
    out['comparison'] = dict(
        usable_in_both=len(shared),
        both_stably_correct=sum(v == t == 'correct' for v, t in shared),
        only_video_stably_correct=sum(v == 'correct' and t != 'correct' for v, t in shared),
        only_text_stably_correct=sum(t == 'correct' and v != 'correct' for v, t in shared),
        neither_stably_correct=sum(v != 'correct' and t != 'correct' for v, t in shared))
    return out


def games(rows):
    """One comparison per player. later_index is the later of the two in the source."""
    groups = ('later', 'earlier')
    if not rows or any(r['group'] not in groups or len(r['video']) != 2
                       or any(type(r[k]) is not int or r[k] not in (0, 1)
                              for k in ('target', 'later_index')) for r in rows):
        raise ValueError('invalid game pair')
    _, stats = analysis(rows, 'video', groups)
    first = sum(r['target'] == 0 for r in rows)
    stats['fixed_a_correct'] = [first, len(rows) - first]
    stats['later_in_source_correct'] = sum(r['target'] == r['later_index'] for r in rows)
    return stats


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as source:
        data = json.load(source)
        print(json.dumps(dict(archive=summarize(data['archive']),
                              greek_games=games(data['greek_games'])), indent=2))
