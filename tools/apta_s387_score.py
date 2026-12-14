# SPDX-License-Identifier: Apache-2.0
"""Score matched pairs only after freezing PCM decisions."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s387_capture import packages


def matched(slow, fast, nominal):
    return bool(slow and fast and abs(slow/nominal-1) <= .01 and
                abs(fast/(2*nominal)-1) <= .01 and abs(fast/(2*slow)-1) <= .01)


def evaluate(folder, records):
    nominal = json.loads(bound(folder/'nominal',
                         '70f222d7059e3b7951d5bb50e46764fe25867dae8821f1ce4890dfb1c7b90b75'))
    rows, rates = [], []
    for i, ((digest, z, names), p) in enumerate(zip(packages(folder), records, strict=True)):
        require(p['source'] == digest, 'pairing')
        if p['reason'] == 'duration':
            status, points = 'duration', None
        else:
            status, points = reference(z.read(names[1]), names[0], p['n']/48)
        rate = 60000/points[0][1] if points else None
        rates.append(rate)
        old = delivery(p['raw']).bpm_x100 if p['reason'] == 'bypass' else 0
        require(bool(old) == (p['reason'] == 'bypass') and
                bool(p.get('bpm')) == (p['reason'] == 'accepted'), 'publication')
        value = p.get('paired', 0)
        level = ('absent' if not value else 'unknown' if not rate else
                 'same' if (value >= 15000) == (rate >= 150) else 'opposite')
        rows.append(dict(group=('slow', 'fast')[i % 2], status=status, level=level,
                         before=grade(old, points), diagnostic=grade(value, points),
                         after=grade(old or value, points),
                         baseline=grade(old or p.get('bpm', 0), points)))
    for i, n in enumerate(nominal):
        ok = matched(*rates[2*i:2*i+2], n)
        rows[2*i]['matched'] = rows[2*i+1]['matched'] = ok
    return rows


def gate(rows):
    for group in ('slow', 'fast'):
        valid = [r for r in rows if r['matched'] and r['group'] == group]
        if len(valid) < 8 or sum(r['before'] == 'absent' and r['after'] == 'correct'
                                 for r in valid) < 2:
            return False
    return all(r['after'] in ('correct', 'absent') if r['before'] == 'absent'
               else r['before'] == r['after'] for r in rows)


def audit(folder, records, scores):
    nominal = json.loads((folder/'nominal').read_bytes())
    target, errors = Counter(), Counter()
    for i, (p, r) in enumerate(zip(records, scores, strict=True)):
        if not r['matched'] or r['before'] != 'absent':
            continue
        if nominal[i//2] == 87:
            target[r['group'], r['after']] += 1
        if r['after'] in ('half', 'double'):
            rates = sorted(rate for rate, _ in p['parts'])
            center = (rates[1]+rates[2])/2
            sign = 1 if p['paired'] >= 15000 else -1
            votes = sum(abs(rate-center) <= .01*center and sign*d >= .02
                        for rate, d in p['parts'])
            errors[r['after'], votes] += 1
    print('nominal 87/174 missing', target, 'wrong votes', errors)


def report(rows):
    print(Counter(r['status'] for r in rows))
    for group in ('slow', 'fast', 'excluded'):
        part = [r for r in rows if (r['group'] if r['matched'] else 'excluded') == group]
        print(group, len(part))
        for key in ('before', 'baseline', 'diagnostic', 'level', 'after'):
            print(key, Counter(r[key] for r in part))
        print('new', Counter(r['after'] for r in part if r['before'] == 'absent'))
    print('passed', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = json.loads(bound(args.capture, args.digest))
    scores = evaluate(args.folder, records)
    with args.output.open('x') as out:
        json.dump(scores, out, allow_nan=False)
    report(scores)
    audit(args.folder, records, scores)
