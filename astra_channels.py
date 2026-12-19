"""Aggregate the fixed repeated-speaker experiment, without releasing player data.

Each private row has cohort (game/archive), language, production, player, target
(0 or 1 in the original order), and one pair of records per mode, original then
reversed. Records contain status (ok, quote, technical), pick, weightA, input,
output and deleted. The two previous conditions use the archived responses
(previous for both cohorts, words for archive). Technical failures need no pick.
"""
from collections import Counter
import json
from pathlib import Path
from statistics import mean
import sys

from astra_transfer import assess, report, average

MODES = ('previous', 'words', 'behavior', 'combined')
COMPARISONS = (('combined', 'words'), ('combined', 'previous'),
               ('behavior', 'words'), ('behavior', 'previous'), ('combined', 'behavior'))
PRIMARY = ('en', 'pt', 'fr')


def prompt(mode, *, language, windows, focus='', reference=None, scope=None, transcript=None):
    """Recreate the instructions and user text for new requests, excluding media.

    Reference is the index of the designated false example, if using examples.
    Callers supply no test key. Times are seconds printed to millisecond precision.
    """
    if mode not in ('words', 'behavior', 'combined'):
        raise ValueError('unknown condition')
    labels = ['A', 'B']
    if reference is not None:
        if type(reference) is not int or reference not in (0, 1):
            raise ValueError('invalid reference')
        refs = ['Reference marked false', 'Reference marked true']
        if reference == 1:
            refs.reverse()
        labels = refs + labels
    if (len(windows) != len(labels)
            or (mode == 'words' and (not transcript or len(transcript) != len(labels)))):
        raise ValueError('wrong number of windows or texts')
    templates = json.loads(Path(__file__).with_name('astra_channels_prompts.json').read_text(encoding='utf8'))
    sections = ['archive' if reference is None else 'game', 'common']
    if mode != 'words':
        sections.append('video')
    sections.append(mode)
    prefix = '' if mode == 'behavior' else language + ' language. '
    if mode != 'words':
        prefix += 'Focus on ' + focus + '. '
    lines = []
    for i, label in enumerate(labels):
        if mode == 'words':
            content = json.dumps(transcript[i], ensure_ascii=False)
        else:
            span = ' to '.join(str(int(t)) if int(t) == t else str(t) for t in windows[i])
            content = 'Window ' + span + ' seconds.'
            if mode == 'combined' and reference is None and scope:
                content += ' Target is ' + scope[i] + '.'
        lines.append(label + ' — ' + content)
    return ' '.join(templates[k] for k in sections), prefix + '\n'.join(lines)


def is_new(row, mode):
    return mode != 'previous' and (mode != 'words' or row['cohort'] == 'game')


def scores(row, include_questionable=False):
    values = {}
    for mode in MODES:
        if len(row[mode]) != 2:
            raise ValueError('expected original and reversed presentations')
        records = []
        for r in row[mode]:
            status = r['status']
            if status not in ('ok', 'quote', 'technical') or (status == 'quote' and mode == 'behavior'):
                raise ValueError('invalid review status')
            if any(type(r[k]) is not int or r[k] < 0 for k in ('input', 'output')):
                raise ValueError('invalid usage')
            if type(r['deleted']) is not bool or (mode == 'words' and r['deleted']):
                raise ValueError('invalid deletion flag')
            records.append(dict(r, usable=status == 'ok' or (status == 'quote' and include_questionable)))
        values[mode] = assess(records, row['target'])
    return values


def paired(data, candidate, control):
    pairs = [(prod, s[candidate], s[control]) for prod, s in data
             if s[candidate]['loss'] is not None and s[control]['loss'] is not None]
    gains = sum(a['outcome'] == 'correct' and b['outcome'] != 'correct' for _, a, b in pairs)
    losses = sum(a['outcome'] != 'correct' and b['outcome'] == 'correct' for _, a, b in pairs)
    a_errors = sum(a['outcome'] == 'wrong' for _, a, _ in pairs)
    b_errors = sum(b['outcome'] == 'wrong' for _, _, b in pairs)
    delta = [(p, int(a['outcome'] == 'correct') - int(b['outcome'] == 'correct')) for p, a, b in pairs]
    prods = {p for p, _ in delta}
    nets = [sum(d for p, d in delta if p != omitted) for omitted in prods] if len(prods) > 1 else []
    change = mean(a['loss'] - b['loss'] for _, a, b in pairs) if pairs else None
    return dict(shared=len(pairs), gains=gains, losses=losses,
                candidate_errors=a_errors, control_errors=b_errors,
                candidate_mse=average(a['loss'] for _, a, _ in pairs),
                control_mse=average(b['loss'] for _, _, b in pairs),
                net_range_omitting_production=[min(nets), max(nets)] if nets else None,
                passes=bool(nets and min(nets) > 0 and gains > losses
                            and a_errors <= b_errors and change <= 0))


def group(rows):
    def evaluate(include):
        return [(r['production'], scores(r, include)) for r in rows]

    def totals(data):
        return {m: report([s[m] for _, s in data]) for m in MODES}

    data = evaluate(False)
    shared = [(p, s) for p, s in data if all(s[m]['loss'] is not None for m in MODES)]
    return dict(players=len(rows), productions=len({p for p, _ in data}),
                results=totals(data), shared_players=len(shared), shared=totals(shared),
                contrasts={a + '_vs_' + b: paired(data, a, b) for a, b in COMPARISONS},
                including_questionable_quotes=totals(evaluate(True)))


def summarize(rows):
    if not rows or len({r['player'] for r in rows}) != len(rows):
        raise ValueError('expected a unique row for each player')
    for r in rows:
        if (not all(r[k] for k in ('player', 'language', 'production'))
                or r['cohort'] not in ('game', 'archive')
                or type(r['target']) is not int or r['target'] not in (0, 1)):
            raise ValueError('invalid metadata')
        scores(r, True)
    games = [r for r in rows if r['cohort'] == 'game']
    archive = [r for r in rows if r['cohort'] == 'archive']
    counts = Counter(r['language'] for r in games)
    # Also omit singleton languages from the pooled public totals to prevent subtraction.
    visible = [r for r in games if counts[r['language']] > 1]
    languages = {k: group([r for r in visible if r['language'] == k])
                 for k in sorted(counts) if counts[k] > 1}
    passes = all(k in languages and languages[k]['contrasts']['combined_vs_' + m]['passes']
                 for k in PRIMARY for m in ('words', 'previous'))
    usage = {}
    for m in MODES:
        calls = [c for r in rows if is_new(r, m) for c in r[m]]
        if calls:
            usage[m] = dict(requests=len(calls), uploads=0 if m == 'words' else len(calls),
                            **{k: sum(c[k] for c in calls) for k in ('input', 'output', 'deleted')})
    return dict(games=group(visible), languages=languages, archive=group(archive) if len(archive) > 1 else None,
                withheld_games=len(games) - len(visible), combined_passes=passes, new_usage=usage)


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf8') as source:
        print(json.dumps(summarize(json.load(source)), indent=2))
