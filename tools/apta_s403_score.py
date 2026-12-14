# SPDX-License-Identifier: Apache-2.0
"""Grade the frozen doubled-clock diagnostic without changing outputs."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s398_score import score
from apta_s402_capture import sources
from apta_s403_capture import archives, measure, packages, paired, transfer


def assess(p, label):
    test = p['test']
    require(test == measure(p, p.get('peaks')), 'measurement replay')
    return dict(**test, label=label, slow=0 < test['rate'] <= 10000)


def evaluate(base, groups):
    original = archives(base)
    require([[{k: v for k, v in p.items() if k != 'test'} for p in g]
             for g in groups[:3]] == original, 'archive replay')
    grades = score(base, groups[:2])
    require(list(grades) == json.loads(bound(base/'s398-20261214/scores.json',
            'f0a60c454167631bbcc7cc924aa28613bbb3f5ae3fd73e74bf79191174a9322b')), 'grades')
    results = []
    for group, labels in zip(groups[:2], grades, strict=True):
        rows = []
        for p, label in zip(group, labels, strict=True):
            require(p['test']['rate'] == next(iter(p['rates']), 0), 'not rank one')
            rows.append(assess(p, label['first']))
        results.append(rows)
    files = (sources(base/'s402-20261214'), packages(base/'s387-20261214'),
             transfer(base/'s390-20261214'))
    for group, old, packages_iter in zip(groups[2:], [original[2]]+paired(base), files,
                                         strict=True):
        rows = []
        for p, prior, (digest, z, names) in zip(group, old, packages_iter, strict=True):
            require(prior['source'] == digest and prior['pcm'] == p['pcm'], 'binding')
            _, points = reference(z.read(names[1]), names[0], prior['n']/48)
            rows.append(assess(p, grade(p['test']['rate'], points)))
        results.append(rows)
    return results


def report(rows, key):
    tested = [r for r in rows if r[key] is not None]
    for name, group in [('all', tested), ('slow', [r for r in tested if r['slow']]),
                        ('proposal', [r for r in tested if r['state'] == 'proposal'])]:
        print(key, name, len(group), Counter((r['label'], r[key]['flag']) for r in group))


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = evaluate(Path(sys.argv[1]), data)
    for cohort in results:
        for feature in ('local', 'path_peaks'):
            report(cohort, feature)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
