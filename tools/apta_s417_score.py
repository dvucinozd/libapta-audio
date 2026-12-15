# SPDX-License-Identifier: Apache-2.0
"""Pair every S417 vote with the unchanged chart grade."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s416_score import impact, verdict
from apta_s417_models import inputs, rows, votes
from apta_s417_screen import screen


def score(base, data):
    records = rows()
    prior = json.loads(bound(Path('screen1'),
                       'aa29fb3463a3101f4bd32078c1e8303603a894d6e2f99f7dc012e7486e5d3c40'))
    require(prior['eligible'] and prior == screen(base, records), 'screen replay')
    cases = ((r, z, names) for r, (_, _, z, names) in zip(records, inputs(base), strict=True)
             if r['primary'])
    groups = {}
    for case, (row, z, names) in zip(data, cases, strict=True):
        require(case['pcm'] == row['pcm'] and set(case['results']) == {'primary'}, 'order')
        _, points = reference(z.read(names[1]), names[0], row['n']/48)
        value = row['primary']
        label = grade(value, points)
        test = case['results']['primary']
        choice = test['decision']
        for key in ('all', label):
            c = groups.setdefault(key, Counter())
            c[label] += 1
            c[impact(value, choice, points)] += 1
            c['choice_'+choice] += 1
            c['windows'] += len(test['paired'])
            c.update('window_'+v for v in test['paired'])
    return dict(groups=groups, verdict=verdict(groups['all']))


if __name__ == '__main__':
    data = json.loads(bound(Path('votes.json'), sys.argv[3]))
    require(data == votes(sys.argv[2], reader=rows), 'vote replay')
    result = score(Path(sys.argv[1]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
