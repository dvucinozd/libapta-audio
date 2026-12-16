# SPDX-License-Identifier: Apache-2.0
"""Matched diagnostic only. Reference clocks identify errors after freezing."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s420_audit import inventory
from apta_s425_score import score as previous
from apta_s426_pairs import capture, choices


def match(chosen, rival, control):
    target = rival*control['chosen']
    options = [(abs(p['rate']*chosen-target), p) for p in control['rivals']]
    if not options:
        return None
    distance, pair = min(options, key=lambda x: x[0])
    return pair if distance*100 <= 2*target else None


def compare(errors, controls):
    counts = Counter(errors=len(errors), controls=len(controls))
    signals = defaultdict(Counter)
    used = set()
    for chosen, rival in errors:
        refs = []
        for i, control in enumerate(controls):
            pair = match(chosen, rival['rate'], control)
            if pair is not None:
                used.add(i)
                refs.append(pair['gaps'])
        counts['links'] += len(refs)
        counts[['unmatched', 'single', 'multiple'][min(len(refs), 2)]] += 1
        if not refs:
            continue
        for key, x in rival['gaps'].items():
            values = [r[key] for r in refs]
            c = signals[key]
            c['above' if x > max(values) else 'below' if x < min(values) else 'inside'] += 1
            c['above_median'] += x > median(values)
            c['error_positive'] += x > 0
            c['control_positive'] += sum(v > 0 for v in values)
    counts['used'] = len(used)
    return dict(counts=counts, signals=signals)


def score(base, data):
    require(data == capture(base), 'pairs replay')
    old = json.loads(bound(base/'s425-20261216/score.json',
                     'fc725ea5f104272c24e1f0ecc4a9acd0c9731bbf68bb8616d611540a27fbd51d'))
    require(old == previous(base, choices(base)), 'S425 grades')
    votes = {r['pcm']: r for r in data}
    errors, controls = defaultdict(list), defaultdict(list)
    totals, native = defaultdict(Counter), Counter()
    for name, group in inventory(base):
        if name == 'S408':
            continue
        for p, pts, _, _ in group:
            row = votes.pop(p['pcm'], None)
            if row is None:
                continue
            chosen = row['chosen']
            label = grade(chosen, pts)
            family = 'DAT' if name == 'S356' else 'chart'
            key = family+('_slow' if chosen <= 10000 else '_fast')
            hits = [v for v in row['rivals'] if grade(v['rate'], pts) == 'correct']
            require(len(hits) <= 1, 'unique target')
            state = ('unknown' if not pts else 'correct' if label == 'correct'
                     else 'error' if hits else 'missing')
            totals[key][state] += 1
            if state == 'correct':
                controls[key].append(row)
            elif state == 'error':
                errors[key].append((chosen, hits[0]))
            if family == 'DAT':
                rank = next((i for i, v in enumerate(row['scans'], 1)
                             if grade(v/10, pts) == 'correct'), 0)
                native[f'{state}_{rank}'] += 1
    require(not votes and sum(totals.values(), Counter()) ==
            Counter(correct=52, error=32, missing=2, unknown=8), 'population')
    return dict(totals=totals, native=native,
                groups={k: compare(errors[k], controls[k]) for k in totals})


if __name__ == '__main__':
    rows = json.loads(bound(Path('pairs.json'), sys.argv[2]))
    report = score(Path(sys.argv[1]), rows)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False)
