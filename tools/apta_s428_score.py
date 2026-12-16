# SPDX-License-Identifier: Apache-2.0
"""Replay S427 clocks after freezing the doubled-rival evidence."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s420_audit import inventory
from apta_s427_score import score as replay
from apta_s428_double import capture, previous


def signature(row):
    return row['rank'], row['access'], row['hit']


def summarize(rows):
    report = {}
    for key in ('path', 'peak', 'any_peak'):
        values = [r[key] for r in rows]
        report[key] = [min(values), median(values), max(values)]
    report['signatures'] = Counter(str(signature(r)) for r in rows)
    report['widths'] = Counter(v for r in rows for v in r['sizes'])
    for key in ('target', 'local'):
        report[key] = Counter(r[key+'_grade'] for r in rows)
    return report


def compare(errors, controls):
    result = {}
    for key in ('rank', 'access', 'hit', 'path', 'peak', 'any_peak'):
        a, b = ([r[key] for r in rows] for rows in (errors, controls))
        if None in a+b:
            result[key] = None
        elif key in ('rank', 'access', 'hit'):
            result[key] = max(v or 4 for v in a) < min(v or 4 for v in b)
        else:
            result[key] = min(a) > max(b)
    def known(rows):
        return Counter(signature(r) for r in rows if r['access'] is not None)
    bad, good = known(errors), known(controls)
    result['shared_errors'] = sum(bad[k] for k in bad.keys() & good.keys())
    result['shared_controls'] = sum(good[k] for k in bad.keys() & good.keys())
    return result


def score(base, data):
    require(data == capture(base), 'capture replay')
    frozen = json.loads(bound(base/'s427-20261216/score.json',
                        '76a65c0f66508e1c4ed567f92fbb957242e95738cf42d37726d7d4f9c8801a35'))
    require(replay(base, previous(base)) == frozen, 'S427 grades')
    items = {r['pcm']: r for r in data}
    groups = defaultdict(list)
    for name, group in inventory(base):
        if name == 'S408':
            continue
        for p, pts, _, _ in group:
            row = items.pop(p['pcm'], None)
            if row is None:
                continue
            label = grade(row['target']//2, pts)
            require(label in ('correct', 'half'), 'unexpected source grade')
            key = 'DAT' if name == 'S356' else label
            require(key != 'DAT' or label == 'correct', 'DAT control')
            groups[key].append(dict(row, target_grade=grade(row['target'], pts),
                                    local_grade=grade(row['local'], pts)))
    require(not items and {k: len(v) for k, v in groups.items()} ==
            {'DAT': 6, 'correct': 5, 'half': 10}, 'comparison groups')
    return dict(groups={k: summarize(v) for k, v in groups.items()},
                comparisons={k: compare(groups['half'], groups[k]) for k in ('DAT', 'correct')})


if __name__ == '__main__':
    data = json.loads(bound(Path('double.json'), sys.argv[2]))
    report = score(Path(sys.argv[1]), data)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False)
