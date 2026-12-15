# SPDX-License-Identifier: Apache-2.0
"""Compare frozen Rust window flags with model votes and chart clocks."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s416_score import impact
from apta_s418_capture import groups


def models(base):
    cases = {}
    for name, file, digest in [
        ('s415', 'capture', '2effe891b05c027ea535235b40dfa0b5ced0cdf1cf105d600259fa7e9070718f'),
        ('s416', 'votes', '0b05bb86660e2daeab379cb8955a7962167c0ee855d159de33615698abdb3db2'),
        ('s417', 'votes', 'ba32420910f701241933e57a3183737d706a1dfb3dc1a9edc63fb1754c8d7bc5')]:
        for row in json.loads(bound(base/(name+'-20261215')/(file+'.json'), digest)):
            require(row['pcm'] not in cases, 'duplicate model case')
            cases[row['pcm']] = ({name: row} if name == 's415' else
                                 {name+'_'+k: v for k, v in row['results'].items()})
    return cases


def compare(c, p, model, points):
    value = p['value']
    label = grade(value, points)
    joint = model['paired']
    require(model.get('value', value) == value and
            len(joint) == len(p['windows']) and
            p['flag'] == (sum(w['vote'] for w in p['windows'])*2 > len(joint)), 'votes')
    c['tracks'] += 1
    c['base_'+label] += 1
    c[impact(value, 'double' if p['flag'] else 'abstain', points)] += 1
    if model['decision'] == 'double':
        c['model_double'] += 1
        if p['flag']:
            c['shared_double'] += 1
    for w, v in zip(p['windows'], joint, strict=True):
        c['windows'] += 1
        c['rust_windows'] += int(w['vote'])
        c['model_windows'] += int(v == 'double')
        c['shared_windows'] += int(w['vote'] and v == 'double')


def passes(report):
    return report['s417_primary']['shared_double'] == 4 and not any(
        c[k] for c in report.values() for k in ('lost', 'wrong', 'unverified'))


def score(base, data):
    host = models(base)
    report = {}
    for _, old, z, names, rates in groups(base):
        _, pts = reference(z.read(names[1]), names[0], old['n']/48)
        tests, models_for_track = data.pop(old['pcm']), host.pop(old['pcm'])
        require(tests.keys() == models_for_track.keys() == rates.keys(), 'sets')
        for k, v in rates.items():
            require(tests[k]['value'] == v, 'rate')
            compare(report.setdefault(k, Counter()), tests[k], models_for_track[k], pts)
    require(not data and not host and {k: c['tracks'] for k, c in report.items()} ==
            {'s417_primary': 9, 's416_primary': 7, 's416_challenge': 33, 's415': 34},
            'coverage')
    require(report['s417_primary']['model_double'] == 4, 'host corrections')
    return dict(groups=report, passed=passes(report))


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    with Path(sys.argv[3]).open('x') as out:
        json.dump(score(Path(sys.argv[1]), data), out, sort_keys=True, allow_nan=False)
