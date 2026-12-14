# SPDX-License-Identifier: Apache-2.0
"""Separate reference access from the final native reason for abstention."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s406_score import reachable
from apta_s408_capture import packages
from apta_s408_score import score
from apta_s409_capture import parts, path_info, previous


def evaluate(base, data):
    archive = previous(base)
    old = json.loads(bound(base/'s408-20261214/scores.json',
                     '1f09d175290cff575ddd11b9d107d962cdb59fa6965590e828bd423370e3e590'))
    require(score(base, archive) == old, 'S408 scores')
    rows = []
    for p, r, trace, (_, z, names) in zip(archive, old, data, packages(base), strict=True):
        info = path_info(trace['lines'], p['raw'])
        require(p['pcm'] == trace['pcm'] and all(trace[k] == v for k, v in info.items()),
                'binding')
        status, pts = reference(z.read(names[1]), names[0], p['n']/48)
        require(status == r['status'], 'support')
        group = ('delivered' if r['kind'] != 'absent' else
                 'stable' if status == 'stable' else 'unsupported')
        values = info.pop('frequency')
        labels = [grade(v/10, pts) for v in values]
        row = dict(group=group, status=status, **info, fundamental=next(iter(labels), 'none'),
                   harmonic=labels[1] if len(labels) == 2 else 'none')
        if values and pts:
            lag = int(trace['lines'][0].split()[1])
            row['access'] = reachable(p['n']//512+1, lag, 60000/pts[0][1])
        if info['fallback']:
            candidates = trace['candidates']
            require(parts(candidates[0]) == trace['parts'] and
                    candidates[0]['tempo'] == values[0], 'shadow')
            row['parts'] = trace['parts']
            if pts:
                row['hit'] = next((i for i, c in enumerate(candidates, 1)
                                   if grade(c['tempo']/10, pts) == 'correct'), 0)
        rows.append(row)
    require(Counter(r['group'] for r in rows) ==
            Counter(stable=82, unsupported=16, delivered=5), 'population')
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = evaluate(Path(sys.argv[1]), data)
    for group in ('stable', 'unsupported', 'delivered'):
        rows = [r for r in results if r['group'] == group]
        print(group, 'retry', sum(r['retry'] for r in rows), 'quarters',
              sum(r['fallback'] for r in rows))
        for key in ('terminal', 'failed', 'fundamental', 'harmonic', 'access', 'hit'):
            print(key, Counter(r.get(key) for r in rows))
        print('all parts', Counter(x for r in rows for x in r.get('parts', [])))
        print('failed parts per track', Counter(4-r['parts'].count('ok')
                                               for r in rows if 'parts' in r))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
