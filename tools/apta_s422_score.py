# SPDX-License-Identifier: Apache-2.0
"""Validate partial decisions and score the frozen S422 run."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from apta_s341 import require, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s409_capture import parts
from apta_s420_audit import inventory
from apta_s422_capture import check


def quarters(lines):
    values = []
    for line in lines:
        if line.startswith(('quarter ', 'skip ')):
            kind, index, value = line.split()
            require(int(index) == len(values), 'quarter order')
            if kind == 'skip':
                require(value in ('quarter_range', 'quarter_edge', 'quarter_energy'), 'reason')
                values.append(0)
            else:
                require(float(value) > 0 and np.isfinite(float(value)), 'rate')
                values.append(float(value))
    require(len(values) in (0, 4), 'incomplete quarters')
    return values


def accepts(values):
    rates = [np.float32(v) for v in values if v]
    if len(rates) not in (2, 3):
        return False
    avg = sum(rates, np.float32(0))/np.float32(len(rates))
    return 40 <= avg <= 300 and max(rates)-min(rates) <= np.float32(.01)*avg


def validate(row, raw, prior=None):
    state = check(raw, row['raw'], row['lines'])
    require(state == row['state'], 'state')
    values = quarters(row['lines'])
    require((state == 'added') == bool(accepts(values)), 'Rust decision')
    if prior is not None:
        require(row['pcm'] == prior['pcm'], 'trace pairing')
        if state == 'prior':
            require(row['lines'] == prior['lines'], 'prior trace')
        else:
            c = prior['candidates'][0]
            require([bool(v) for v in values] == [p == 'ok' for p in parts(c)], 'support')
            require(all(not v or np.float32(v) == np.float32(t)
                        for v, t in zip(values, c['tempi'], strict=True)), 'refinement')
            require(f"frequency false {c['tempo']}" in row['lines'], 'first rate')
    return state, sum(bool(v) for v in values)


def verdict(totals):
    return totals['correct'] > 0 and totals['added'] == totals['correct']


def score(base, data):
    verify(base)
    traces = {}
    for key, folder, digest in [
        ('S356', 's421-20261215', '10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98'),
        ('S408', 's409-20261214', '4c18d7bf8521f3d71ab1722fb481dc0b512108fab672ac0815e10e4f9aaed57c')]:
        traces[key] = json.loads(bound(base/folder/'capture.json', digest))
    require(len(data) == len({r['pcm'] for r in data}) == 402, 'population')
    report = {}
    items = ((name, i, p, pts) for name, group in inventory(base)
             for i, (p, pts, _, _) in enumerate(group))
    for (name, i, p, pts), row in zip(items, data, strict=True):
        require(p['pcm'] == row['pcm'], 'pairing')
        prior = traces[name][i] if name in traces else None
        state, count = validate(row, p['raw'], prior)
        for key in (name, 'all'):
            c = report.setdefault(key, Counter())
            c[state] += 1
            if state == 'added':
                label = grade(delivery(row['raw']).bpm_x100, pts)
                c[label] += 1
                c[f'{count}_{label}'] += 1
            elif state == 'absent':
                c[f'withheld_{count}'] += 1
    require(report['all']['prior'] == 99, 'controls')
    return dict(passed=verdict(report['all']), groups=report)


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    result = score(Path(sys.argv[1]), data)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
