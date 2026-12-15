# SPDX-License-Identifier: Apache-2.0
"""Attribute S356 non-deliveries using frozen traces and verified DAT clocks."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require, songs, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s398_capture import rank
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s406_score import reachable
from apta_s409_capture import parts
from apta_s420_audit import dat
from apta_s421_capture import check


def attribute(p, pts, trace):
    info = check(trace, p['raw'])
    require(rank(p['windows']) == p['rates'], 'S398 replay')
    state, rate = decision(p)
    require((state, rate) == (p['test']['state'], p['test']['rate']), 'S399 replay')
    if delivery(p['raw']).bpm_x100:
        require(state == 'prior', 'delivery')
        return dict(terminal=info['terminal'], prior=True)
    require(state != 'prior', 'abstention')
    target = 60000/pts[0][1]
    proposal = state == 'proposal'
    if proposal:
        require(grade(rate, pts) == 'correct', 'S399 proposal')
    local_rank = next((i for i, v in enumerate(p['rates'], 1) if grade(v, pts) == 'correct'), 0)
    candidates = trace['candidates']
    hit = next((i for i, c in enumerate(candidates, 1)
                if grade(c['tempo']/10, pts) == 'correct'), 0)
    access = reachable(trace['n']//512+1, candidates[0]['lag'], target) if candidates else None
    labels = [grade(v/10, pts) for v in info['frequency']]
    return dict(prior=False, terminal=info['terminal'], failed=info['failed'],
                first=labels[0] if labels else 'none',
                harmonic=labels[1] if len(labels) == 2 else 'none',
                access=access, native=hit, local=local_rank, proposal=proposal,
                parts=parts(candidates[0]) if candidates else [],
                stable=bool(hit and candidates[hit-1]['stable']))


def score(base, data):
    verify(base)
    rows = []
    for trace, (p, pts, _, _), (_, _, old) in zip(
            data, dat(base, original(base)[1]), songs(base), strict=True):
        require(trace['pcm'] == p['pcm'] == old['pcm'] and trace['n'] == old['n'], 'pairing')
        rows.append(attribute(p, pts, trace))
    missing = [r for r in rows if not r['prior']]
    require(len(rows) == 119 and len(missing) == 58 and
            Counter(r['local'] for r in missing) == {1: 46, 2: 6, 3: 2, 0: 4} and
            sum(r['proposal'] for r in missing) == 7, 'S420 totals')
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    rows = score(Path(sys.argv[1]), data)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(rows, out, sort_keys=True, allow_nan=False)
    for name in ('all', 'proposals'):
        cases = [r for r in rows if not r['prior'] and (name == 'all' or r['proposal'])]
        print(name)
        for key in ('terminal', 'failed', 'first', 'harmonic', 'access', 'native', 'stable'):
            print(key, Counter(r[key] for r in cases))
        print('ranks', Counter((r['native'], r['local']) for r in cases))
        print('stops', Counter((r['terminal'], r['access'], r['first']=='correct') for r in cases))
