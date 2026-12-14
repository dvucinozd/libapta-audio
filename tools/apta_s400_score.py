# SPDX-License-Identifier: Apache-2.0
"""Time-local reference extent and S399 replay. No changes to grades."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s375_score import references
from apta_s386_capture import bound, packages
from apta_s386_score import reference
from apta_s398_score import score
from apta_s399_score import assess
from apta_s400_changes import check, near, records


def chart(data, name, duration):
    status, points = reference(data, name, duration)
    require(status in ('stable', 'variable'), 'chart integrity')
    if status == 'variable':
        lines = data.decode('utf-8-sig').splitlines()
        points = []
        active = False
        for line in map(str.strip, lines):
            if line.startswith('['):
                active = line == '[TimingPoints]'
            elif active and line and not line.startswith('//'):
                fields = line.split(',')
                if fields[6].strip() == '1':
                    points.append((float(fields[0]), float(fields[1])))
    spans = []
    for i, point in enumerate(points):
        a = max(0, point[0])
        b = min(duration, points[i+1][0]) if i+1 < len(points) else duration
        if b > a:
            spans.append((a, b, 6000000/point[1]))
    return status, spans


def extent(spans, windows, decision):
    rate = decision['rate']
    if not rate:
        return None
    off = []
    for a, b, bpm in spans:
        if not near(rate, bpm):
            if off and a == off[-1][1]:
                off[-1][1] = b
            else:
                off.append([a, b])
    centers = []
    for i, (w, flag) in enumerate(zip(windows, decision['flags'], strict=True)):
        start = i*3000
        center = start+6000
        ref = next((v for a, b, v in spans if a <= center < b), None)
        if ref is not None and not near(rate, ref):
            centers.append(dict(contrary=flag, local=any(near(x, ref) for x in w),
                                proposed=any(near(x, rate) for x in w),
                                complete=any(a <= start and start+12000 <= b for a, b in off)))
    return dict(covered=sum(b-a for a, b, _ in spans), off=sum(b-a for a, b in off),
                longest=max((b-a for a, b in off), default=0), centers=centers)


def evaluate(base, decisions):
    data, prior = records(base)
    grades = score(base, data)
    expected = json.loads(bound(base/'s399-20261214/scores.json',
                          '8eb893f213124dc33859135a2c49e8582e7bb5d4fc077bbb43e67174dd1a0a06'))
    results = []
    for group, votes, labels, old, new in zip(data, prior, grades, expected, decisions, strict=True):
        rows = []
        for p, vote, label, previous, d in zip(group, votes, labels, old, new, strict=True):
            require(list(assess(p, label, vote)) == previous and check(p, vote) == d, 'replay')
            rows.append(dict(before=previous[0], after='withheld' if vote.get('bpm')
                             and not d['bpm'] else previous[0]))
        results.append(rows)
    folder = base/'s386-20261214'
    frozen = json.loads(bound(folder/'capture.json',
                        '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    for (digest, z, names), r, p, d, row in zip(packages(folder), frozen, data[0],
                                               decisions[0], results[0], strict=True):
        require(digest == r['source'], 'source')
        status, spans = chart(z.read(names[1]), names[0], r['n']/48)
        if status == 'variable' or row['before'] == 'correct':
            row.update(status=status, extent=extent(spans, p['windows'], d),
                       veto=d['veto'], duration=r['n']/48)
    for (r, truth), p, d, row in zip(references(base, 'full'), data[1],
                                     decisions[1], results[1], strict=True):
        if row['before'] == 'correct':
            spans = [(a, b, 6000000/(b-a)) for a, b in zip(truth, truth[1:])]
            row.update(status='DAT', extent=extent(spans, p['windows'], d),
                       veto=d['veto'], duration=r['n']/48)
    return results


if __name__ == '__main__':
    rows = evaluate(Path(sys.argv[1]), json.loads(bound(Path(sys.argv[2]), sys.argv[3])))
    all_rows = sum(rows, [])
    require(Counter(r['status'] for r in all_rows if 'status' in r)
            == Counter(variable=4, stable=3, DAT=7), 'audit coverage')
    print(Counter((r['before'], r['after']) for r in all_rows))
    print(Counter((r['status'], r['veto']) for r in all_rows if 'status' in r))
    print('pass', Counter(r['after'] for r in all_rows) ==
          Counter(prior=73, absent=79, correct=10, withheld=1))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(rows, out, allow_nan=False)
