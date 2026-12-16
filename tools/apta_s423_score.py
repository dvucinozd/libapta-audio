# SPDX-License-Identifier: Apache-2.0
"""Compare archived DJ clocks with unchanged S341 and partial-quarter S422."""
from collections import Counter
import csv
import json
import math
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s422_score import validate
from apta_s423_capture import inputs


def verdict(rows):
    if any(r['state'] == 'added' and not r['correct'] for r in rows):
        return 'reject'
    if any(r['state'] == 'added' and not r['duplicate'] for r in rows):
        return 'pass'
    return 'inconclusive'


def evaluate(value, period):
    require(math.isfinite(period) and period > 0, 'clock')
    error = abs(value*period/288000000-1)
    return dict(correct=error <= .01, relative=100*error,
                absolute=abs(value/100-2880000/period))


def score(base, data, path):
    verify(base)
    bound(path, 'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8')
    with path.open() as f:
        labels = list(csv.DictReader(f))
    refs = {r['track']: float(r['beat_period_frames']) for r in labels}
    require(len(refs) == len(labels) and len({p['pcm'] for p in data}) == 59, 'inventory')
    rows = []
    for p, (_, old) in zip(data, inputs(base), strict=True):
        state, count = validate(p, old['raw'])
        period = refs[old['key']]
        d = delivery(p['raw'])
        row = dict(state=state, duplicate=p['duplicate'], count=count)
        if state != 'absent':
            row.update(evaluate(d.bpm_x100, period))
            if state == 'prior':
                require(row['correct'], 'S363 grade')
        if state != 'prior':
            row['skips'] = [s.split()[-1] for s in p['lines'] if s.startswith('skip ')]
            first = [int(s.split()[-1]) for s in p['lines'] if s.startswith('frequency false ')]
            row['first'] = evaluate(first[0]/10, period)['correct'] if first else None
        rows.append(row)
    require(sum(r['state'] == 'prior' for r in rows) == 54, 'bypass')
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    rows = score(Path(sys.argv[1]), data, Path(sys.argv[3]))
    print(verdict(rows), Counter(r['state'] for r in rows))
    for state in ('prior', 'added', 'absent'):
        group = [r for r in rows if r['state'] == state]
        for field in ('absolute', 'relative'):
            values = [r[field] for r in group if field in r]
            if values:
                print(state, field, median(values), max(values))
        if state != 'prior':
            print(state, Counter((r['count'], r['first']) for r in group),
                  Counter(v for r in group for v in r['skips']))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(rows, out, sort_keys=True, allow_nan=False)
