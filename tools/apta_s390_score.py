# SPDX-License-Identifier: Apache-2.0
"""Score both frozen cohorts. Keep exclusions in the safety check."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s387_score import evaluate, matched
from apta_s390_capture import packages, transfer

KEYS = ('paired', 'spectral', 'rhythmic', 'joint')


def evaluate_set(records, folder, dev):
    nominal = json.loads(bound(folder/'nominal',
                         '70f222d7059e3b7951d5bb50e46764fe25867dae8821f1ce4890dfb1c7b90b75'
                         if dev else
                         'e79d63ea7b40aec309e8fc777ca57d52fa9f1353c332f4525c18eac8794795ce'))
    rows, rates = [], []
    sources = packages(folder) if dev else transfer(folder)
    for i, ((digest, z, names), p) in enumerate(zip(sources, records, strict=True)):
        require(digest == p['source'], 'source')
        status, points = (('duration', None) if p['reason'] == 'duration' else
                          reference(z.read(names[1]), names[0], p['n']/48))
        rates.append(60000/points[0][1] if points else None)
        old = delivery(p['raw']).bpm_x100 if p['reason'] == 'bypass' else 0
        require(bool(old) == (p['reason'] == 'bypass'), 'control')
        row = dict(group=('slow', 'fast')[i % 2], status=status, before=grade(old, points))
        for key in KEYS:
            value = p.get(key, 0)
            require(value in (0, p.get('paired', 0)), 'unexpected rate')
            row[key] = grade(old or value, points)
        rows.append(row)
    require(len(rows) == 2*len(nominal), 'pair count')
    for i, n in enumerate(nominal):
        ok = matched(*rates[2*i:2*i+2], n)
        rows[2*i]['matched'] = rows[2*i+1]['matched'] = ok
    if dev:
        for r, old in zip(rows, evaluate(folder, records), strict=True):
            require(r['paired'] == old['after'] and r['matched'] == old['matched'], 'replay')
    return rows


def gate(rows):
    for group in ('slow', 'fast'):
        valid = [r for r in rows if r['matched'] and r['group'] == group]
        if len(valid) < 8 or sum(r['before'] == 'absent' and r['joint'] == 'correct'
                                 for r in valid) < 2:
            return False
    return all(r['joint'] == r['before'] if r['before'] != 'absent' else
               r['joint'] == 'correct' or
               (r['joint'] == 'absent' and r['paired'] != 'correct') for r in rows)


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[1]), sys.argv[2]))
    scores = []
    for cohort, folder in zip(data, (Path(sys.argv[3]), Path.cwd()), strict=True):
        rows = evaluate_set(cohort, folder, not scores)
        scores.append(rows)
        print(Counter(r['status'] for r in rows), 'passed', gate(rows))
        for group in ('slow', 'fast', 'excluded'):
            part = [r for r in rows if (r['group'] if r['matched'] else 'excluded') == group]
            print(group, Counter(r['before'] for r in part))
            for key in KEYS:
                print(key, Counter(r[key] for r in part if r['before'] == 'absent'))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(scores, out, allow_nan=False)
