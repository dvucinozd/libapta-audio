# SPDX-License-Identifier: Apache-2.0
"""Score doubling only. Keep the two development tests separate."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s416_capture import inputs
from apta_s416_models import rows, votes, SETS


def impact(value, decision, points):
    before = grade(value, points)
    if decision != 'double':
        return 'unchanged'
    if before == 'unknown':
        return 'unverified'
    if before == 'correct':
        return 'lost'
    return 'fix' if grade(value*2, points) == 'correct' else 'wrong'


def verdict(c):
    if any(c[k] for k in ('lost', 'wrong', 'unverified')):
        return 'reject'
    if not c['correct'] or not c['half']:
        return 'inconclusive'
    return 'pass' if c['fix'] else 'reject'


def score(base, data):
    archive = json.loads(bound(base/'s403-20261214/scores.json',
                         '1e9df48b4d5b266c7ddaa9f9b2977426e4fceb722a464f8b240e4441a45fcfe8'))
    lookup = {p['pcm']: p['results'] for p in data}
    require(len(lookup) == len(data), 'duplicate')
    result = {k: {name: Counter() for name in ('S387', 'S390', 'all')} for k in SETS}
    for i, (row, old, (p, o, z, names)) in enumerate(zip(
            rows(), sum(archive[-2:], []), inputs(base), strict=True)):
        require(row['pcm'] == o['pcm'] and row['n'] == o['n'], 'pairing')
        _, points = reference(z.read(names[1]), names[0], row['n']/48)
        require(grade(p['test']['rate'], points) == old['label'], 'S403')
        cases = lookup.pop(row['pcm'], {})
        require(set(cases) == {k for k in SETS if row[k]}, 'selection')
        for k, case in cases.items():
            value = row[k]
            decision = case['decision']
            label = grade(value, points)
            change = impact(value, decision, points)
            for name in ('S387' if i < 32 else 'S390', 'all'):
                c = result[k][name]
                c['tracks'] += 1
                c[label] += 1
                c[change] += 1
                c['choice_'+decision] += 1
                c['windows'] += len(case['paired'])
                c.update('window_'+v for v in case['paired'])
    require(not lookup, 'unpaired')
    for k in SETS:
        result[k]['verdict'] = verdict(result[k]['all'])
    return result


if __name__ == '__main__':
    data = json.loads(bound(Path('votes.json'), sys.argv[3]))
    require(data == votes(sys.argv[2]), 'votes changed')
    result = score(Path(sys.argv[1]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
