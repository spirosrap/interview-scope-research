"""Score paired survey rows after checking the target in the app's aligned captions.

Use python astra_effort.py private.json to print only aggregate results.
Input is a list of pairs with a public-record label and one private record per
effort. A null estimate denotes no usable percentage. A failed review cannot
contribute to either the accuracy denominator or the abstention count.
"""
import json
import statistics
import sys
from collections import Counter

LEVELS = ('medium', 'max')
LABELS = ('supported', 'contradicted')


def decision(row):
    if not row['usable']:
        return 'failed'
    value = row['estimate']
    if value is None:
        return 'abstained'
    if type(value) is not int or not 0 <= value <= 100:
        raise ValueError('invalid percentage')
    if value == 50:
        return 'abstained'
    return 'contradicted' if value > 50 else 'supported'


def summarize(pairs):
    if not pairs or any(x['label'] not in LABELS for x in pairs):
        raise ValueError('missing data or invalid label')
    summary = {'pairs': len(pairs), 'labels': dict(Counter(x['label'] for x in pairs))}
    decisions = {}
    for level in LEVELS:
        rows = [x[level] for x in pairs]
        if any(row['effort'] != level for row in rows):
            raise ValueError('wrong effort')
        calls = [decision(row) for row in rows]
        decisions[level] = calls
        counts = Counter((x['label'], call) for x, call in zip(pairs, calls))
        answered = sum(c in LABELS for c in calls)
        right = sum(counts[label, label] for label in LABELS)
        usable = sum(c != 'failed' for c in calls)
        tokens = {key: sum(row[key] for row in rows)
                  for key in ('input', 'output', 'reasoning', 'cached')}
        tokens['total'] = tokens['input'] + tokens['output']
        summary[level] = {
            'usable': usable, 'failed': len(rows) - usable,
            'decisions': answered, 'correct': right,
            'coverage': answered / usable if usable else None,
            'accuracy': right / answered if answered else None,
            'abstentions': {s: counts[s, 'abstained'] for s in LABELS},
            'false_alarms': counts['supported', 'contradicted'],
            'misses': counts['contradicted', 'supported'],
            'tokens': tokens, 'deleted': sum(row['deleted'] for row in rows),
            'median_response_seconds': round(statistics.median(row['ms'] for row in rows) / 1000, 2),
            'median_reasoning_tokens': statistics.median(row['reasoning'] for row in rows),
            'median_frames': statistics.median(row['frames'] for row in rows),
        }
    shared = [(x['label'], a, b) for x, a, b in zip(pairs, decisions['medium'], decisions['max'])
              if a in LABELS and b in LABELS]
    summary['paired'] = {
        'both_decided': len(shared),
        'max_gains': sum(b == t and a != t for t, a, b in shared),
        'max_losses': sum(b != t and a == t for t, a, b in shared),
        'medium_accuracy': sum(a == t for t, a, b in shared) / len(shared) if shared else None,
        'max_accuracy': sum(b == t for t, a, b in shared) / len(shared) if shared else None,
    }
    return summary


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as source:
        print(json.dumps(summarize(json.load(source)), indent=2))
