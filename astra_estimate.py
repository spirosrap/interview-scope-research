"""Aggregate private target rows selected from the archive without looking at the numbers."""
import json
import sys
from collections import Counter
from astra_effort import decision


def summarize(rows):
    result = {}
    labels = ('supported', 'contradicted')
    if not rows or any(r['label'] not in labels for r in rows):
        raise ValueError('invalid labels')
    for label in labels:
        items = [r for r in rows if r['label'] == label]
        counts = Counter(decision({'usable': True, 'estimate': r['value']}) for r in items)
        result[label] = {
            'items': len(items),
            'below_50': counts['supported'],
            'above_50': counts['contradicted'],
            'neutral': sum(r['value'] == 50 for r in items),
            'missing': sum(r['value'] is None for r in items),
        }
    correct = result['supported']['below_50'] + result['contradicted']['above_50']
    errors = result['supported']['above_50'] + result['contradicted']['below_50']
    calls = correct + errors
    result['estimates'] = sum(r['value'] is not None for r in rows)
    result['decisions'] = calls
    result['coverage'] = calls / len(rows)
    result['agreement_on_decisions'] = correct / calls if calls else None
    return result


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(summarize(json.load(f)), indent=2))
