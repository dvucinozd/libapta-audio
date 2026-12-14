# SPDX-License-Identifier: Apache-2.0
"""Score frozen decisions against independent pre-timed audio templates."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from apta_rekordbox_grid import _f1
from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound, packages


def reference(data, filename, duration):
    section, files, points = '', [], []
    for line in data.decode('utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('//'):
            continue
        if line.startswith('['):
            section = line
        elif section == '[General]' and line.startswith('AudioFilename:'):
            files.append(line.partition(':')[2].strip())
        elif section == '[TimingPoints]':
            parts = line.split(',')
            if len(parts) < 7 or parts[6].strip() not in ('0', '1'):
                return 'format', None
            if int(parts[6]) == 0:
                continue
            t, period = map(float, parts[:2])
            if not math.isfinite(t) or not 200 <= period <= 1500:
                return 'range', None
            points.append((t, period, int(parts[2])))
    if files != [filename]:
        return 'audio', None
    if not points or any(b[0] < a[0] for a, b in zip(points, points[1:])):
        return 'timing', None
    start, period, _ = points[0]
    if start > duration*.2 or max(start, start % period)+15*period >= duration:
        return 'coverage', None
    periods = [p for _, p, _ in points]
    if max(periods) > min(periods)*1.001:
        return 'variable', None
    return 'stable', points


def grade(value, points):
    if not value:
        return 'absent'
    if not points:
        return 'unknown'
    for name, scale in [('correct', 1), ('half', .5), ('double', 2)]:
        target = 6000000*scale
        if abs(value*points[0][1]-target) <= target*.01:
            return name
    return 'other'


def grid(beats, point, duration):
    start, period, _ = point
    offset = start % period
    truth = [round(offset+i*period) for i in range(math.ceil(duration/period))
             if offset+i*period < duration]
    def split(events, q):
        return [v for v in events if q*duration <= 4*v < (q+1)*duration]
    full = _f1(beats, truth)
    quarters = [_f1(split(beats, q), split(truth, q)) for q in range(4)]
    return dict(full=full, quarters=quarters, passed=full >= .8 and min(quarters) >= .7)


def evaluate(folder, rows):
    scores = []
    for (digest, z, names), p in zip(packages(folder), rows, strict=True):
        require(p['source'] == digest, 'changed pairing')
        if p['reason'] == 'duration':
            continue
        duration = p['n']/48
        status, points = reference(z.read(names[1]), names[0], duration)
        d = delivery(p['raw']) if p['reason'] == 'bypass' else None
        before = d.bpm_x100 if d else 0
        require(bool(before) == (p['reason'] == 'bypass') and
                bool(p.get('bpm')) == (p['reason'] == 'accepted'), 'publication')
        row = dict(reason=p['reason'], status=status, before=grade(before, points),
                   median=grade(before or p['median'], points),
                   after=grade(before or p['bpm'], points), emitted=bool(d and d.beats))
        if points and len(points) == 1 and d and d.beats:
            row['grid'] = grid([b[0] for b in d.beats], points[0], duration)
            if d.meter and points[0][2] > 0:
                row['meter'] = d.meter == points[0][2]
        scores.append(row)
    return scores


def gate(rows):
    new = [r for r in rows if r['reason'] == 'accepted']
    return bool(new) and all(r['after'] == 'correct' for r in new) and all(
        r['after'] == r['before'] for r in rows if r['reason'] == 'bypass')


def report(rows):
    print(Counter(r['status'] for r in rows), Counter(r['reason'] for r in rows))
    for group in (rows, [r for r in rows if r['reason'] != 'bypass']):
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in group))
    print('grids', sum(r['emitted'] for r in rows),
          Counter(r['grid']['passed'] for r in rows if 'grid' in r))
    print('numerator', Counter(r['meter'] for r in rows if 'meter' in r))
    print('transfer pass', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = evaluate(args.folder, json.loads(bound(args.capture, args.digest)))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    report(records)
