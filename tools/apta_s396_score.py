# SPDX-License-Identifier: Apache-2.0
"""Score frozen decisions, stratifying by reference only after capture."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound, packages
from apta_s386_score import evaluate, grade, reference
from apta_s395_coverage import audit
from apta_s396_capture import replay

BANDS = ((80, 95), (160, 190))


def region(points):
    if not points:
        return 'unknown'
    bpm = 60000/points[0][1]
    if any(lo-1e-6 <= bpm <= hi+1e-6 for lo, hi in BANDS):
        return 'inside'
    if any(grade(100*b, points) == 'correct' for pair in BANDS for b in pair):
        return 'edge'
    return 'outside'


def classify(p, before, points):
    info = audit(p, points)
    return dict(region=region(points), before=before, hit=info['hit'],
                paired=grade(p['paired'], points), joint=grade(p['joint'], points))


def score(folder, records):
    replay(folder, records)
    baseline = json.loads(bound(folder/'scores.json',
                          '1343ffd98f1392b4b3f38ac01ebb7718a5b31d58241c37e3c7b5c452062464bd'))
    require(evaluate(folder, records) == baseline, 'S386 grade replay')
    results = []
    for (_, z, names), p, s in zip(packages(folder), records, baseline, strict=True):
        status, points = reference(z.read(names[1]), names[0], p['n']/48)
        require(status == s['status'], 'reference')
        results.append(classify(p, s['before'], points))
    return results


def report(rows):
    for group in ('outside', 'edge', 'inside', 'unknown'):
        subset = [r for r in rows if r['region'] == group]
        print(group, len(subset), Counter(r['before'] for r in subset))
        for mode in ('raw', 'additions'):
            selected = [r for r in subset if mode == 'raw' or r['before'] == 'absent']
            for key in ('hit', 'paired', 'joint'):
                print(mode, key, Counter(r[key] for r in selected))


if __name__ == '__main__':
    records = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), records)
    report(results)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
