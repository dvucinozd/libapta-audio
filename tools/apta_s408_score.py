# SPDX-License-Identifier: Apache-2.0
"""Grade frozen ratio observations. No selector or new publication."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s408_capture import decide, packages


def score(base, data):
    rows = []
    for (digest, z, names), p in zip(packages(base), data, strict=True):
        require(p['source'] == digest, 'pairing')
        if not names[0].lower().endswith('.mp3'):
            require(p['kind'] == 'format', 'format')
            rows.append(dict(kind='format', status='excluded'))
            continue
        status, pts = reference(z.read(names[1]), names[0], p['n']/48)
        row = dict(kind=p['kind'], status=status)
        rows.append(row)
        if p['kind'] == 'absent':
            require(not delivery(p['raw']).bpm_x100, 'absent')
            continue
        require(all(p[k] == v for k, v in decide(p['raw'], p['candidates']).items()), 'replay')
        row.update(ratio=p['ratio'], native=grade(p['native'], pts),
                   alternative=grade(p['alt']/10, pts), slow=p['native'] <= 10000)
    return rows


def screen(rows):
    eligible = [r for r in rows if r['kind'] == 'tempo' and r['status'] == 'stable']
    triple = [r for r in eligible if r['ratio'] == '3/2']
    double = [r for r in eligible if r['ratio'] == '2/1']
    slow = sum(r['slow'] and r['native'] == 'correct' for r in double)
    enough = min(len(triple), len(double)) >= 4 and slow >= 2
    violations = sum(r['native'] == 'correct' or r['alternative'] != 'correct' for r in triple)
    violations += sum(r['native'] != 'correct' or r['alternative'] == 'correct' for r in double)
    return dict(three_two=len(triple), two_one=len(double), slow=slow, enough=enough,
                violations=violations, verdict='reject' if violations else
                'replicated' if enough else 'insufficient')


if __name__ == '__main__':
    results = score(Path(sys.argv[1]), json.loads(bound(Path(sys.argv[2]), sys.argv[3])))
    print(Counter((r['kind'], r['status']) for r in results))
    for kind in ('tempo', 'grid'):
        print(kind, Counter((r['ratio'], r['native'], r['alternative'])
                            for r in results if r['kind'] == kind))
    print(screen(results))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
