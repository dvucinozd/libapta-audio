# SPDX-License-Identifier: Apache-2.0
"""Post-score diagnostics on pinned S386 outputs. No altered predictions."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound, packages
from apta_s386_score import evaluate, reference


def audit(folder, capture, scores):
    rows = json.loads(bound(capture, '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    results = json.loads(bound(scores, '1343ffd98f1392b4b3f38ac01ebb7718a5b31d58241c37e3c7b5c452062464bd'))
    require(evaluate(folder, rows) == results, 'score mismatch')
    bands, failures = Counter(), []
    for (_, z, names), p, r in zip(packages(folder), rows, results, strict=True):
        duration = p['n']/48
        _, points = reference(z.read(names[1]), names[0], duration)
        if not points:
            continue
        start, period, _ = points[0]
        if r['reason'] != 'bypass':
            bands[60000/period >= 160, r['median']] += 1
        if 'grid' not in r or r['grid']['passed']:
            continue
        d = delivery(p['raw'])
        quarters = []
        for q in range(4):
            times = [t for t, _, _ in d.beats if q*duration <= 4*t < (q+1)*duration]
            errors = [abs((t-start+period/2) % period-period/2) for t in times]
            quarters.append((round(len(times)*4*period/duration, 2),
                             round(median(errors)) if errors else None))
        failures.append((round(d.bpm_x100*period/6000000, 5), quarters))
    return bands, failures


if __name__ == '__main__':
    print(audit(*map(Path, sys.argv[1:])))
