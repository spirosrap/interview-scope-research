"""Compare four combined settings using the private astra_combined_max schema.

Each row adds high and xhigh using the same record format as medium and max.
Use after verifying effort, prompt, video, and quote attribution. Keep the
public pooled and language breakdowns on the same non-singleton population.
"""
from collections import Counter
from fractions import Fraction
import json
import sys

from astra_channels import paired, PRIMARY
from astra_combined_max import score_pair, usage, STABLE
from astra_transfer import report

LEVELS = ('medium', 'high', 'xhigh', 'max')
COMPARISONS = (('high', 'medium'), ('xhigh', 'medium'), ('high', 'max'),
               ('xhigh', 'max'), ('xhigh', 'high'), ('max', 'medium'))


def leaders(results):
    """Return all leaders using unrounded accuracy and ignoring zero decisions."""
    ratios = {}
    for level, counts in results.items():
        n = counts['correct'] + counts['wrong']
        if n:
            ratios[level] = Fraction(counts['correct'], n)
    best = max(ratios.values(), default=None)
    return [level for level, ratio in ratios.items() if ratio == best]


def group(rows):
    def score(include):
        return [(r['production'], {e: score_pair(r[e], r['target'], include)
                                   for e in LEVELS}) for r in rows]

    def counts(data):
        return {e: report([s[e] for _, s in data]) for e in LEVELS}

    data = score(False)
    shared = [(p, s) for p, s in data if all(s[e]['loss'] is not None for e in LEVELS)]
    stable = [(p, s) for p, s in shared if all(s[e]['outcome'] in STABLE for e in LEVELS)]
    results = counts(data)
    common = counts(shared)
    on_decisions = counts(stable)
    sensitivity = counts(score(True))
    return dict(
        players=len(rows), productions=len({p for p, _ in data}),
        results=results, leaders=leaders(results),
        shared_players=len(shared), shared=common, shared_leaders=leaders(common),
        stable_players=len(stable), stable=on_decisions, stable_leaders=leaders(on_decisions),
        contrasts={a + '_vs_' + b: paired(data, a, b) for a, b in COMPARISONS},
        including_questionable_quotes=sensitivity, sensitivity_leaders=leaders(sensitivity),
    )


def summarize(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('one row per distinct speaker required')
    for row in rows:
        if (row['cohort'] not in ('game', 'archive')
                or not all(row[k] for k in ('player', 'production', 'language'))
                or type(row['target']) is not int or row['target'] not in (0, 1)):
            raise ValueError('invalid metadata')
        for e in LEVELS:
            score_pair(row[e], row['target'], True)
    games = [r for r in rows if r['cohort'] == 'game']
    archive = [r for r in rows if r['cohort'] == 'archive']
    sizes = Counter(r['language'] for r in games)
    visible = [r for r in games if sizes[r['language']] > 1]
    languages = {k: group([r for r in visible if r['language'] == k])
                 for k in sorted(sizes) if sizes[k] > 1}
    passes = {}
    for candidate, control in COMPARISONS:
        key = candidate + '_vs_' + control
        passes[key] = all(lang in languages and languages[lang]['contrasts'][key]['passes']
                          for lang in PRIMARY)
    return dict(games=group(visible), languages=languages, withheld_games=len(games) - len(visible),
                archive=group(archive) if len(archive) > 1 else None, transfer_checks=passes,
                usage={e: usage([c for r in rows for c in r[e]]) for e in LEVELS})


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as source:
        print(json.dumps(summarize(json.load(source)), indent=2))
