# SPDX-License-Identifier: Apache-2.0
"""Score pinned local evidence, separating shadow flags from actual vetoes."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s400_score import chart
from apta_s401_local import flagged
from apta_s401_score import timing
from apta_s402_capture import decision, sources


def slowdowns(spans):
    totals = Counter()
    for a, b, rate in spans:
        totals[rate] += b-a
    dominant = max(totals, key=totals.get)
    started = False
    intervals = []
    for a, b, rate in spans:
        started |= rate == dominant
        if started and rate <= .95*dominant:
            if intervals and intervals[-1][1] == a:
                intervals[-1][1] = b
            else:
                intervals.append([a, b])
    return [(a, b) for a, b in intervals if b-a >= 12000]


def assess(p, data, name):
    state, rate = decision(p)
    flags = p['flagged']
    require((state, rate) == (p['state'], p['rate']) and
            len(p['peaks']) == p['n']//48000-11 and
            flagged(p['peaks'], rate) == flags, 'decision replay')
    duration = p['n']/48
    status, spans = chart(data, name, duration)
    _, points = reference(data, name, duration)
    label = grade(rate, points) if status == 'stable' else 'unknown'
    before = label if state == 'proposal' else state
    after = 'withheld' if state == 'proposal' and flags else before
    centers = [i+6 for i in flags]
    slow = slowdowns(spans)
    return dict(status=status, state=state, before=before, after=after,
                clock=label, veto=bool(flags), quiet=bool(p['quiet']),
                quiet_hit=any(a <= c < a+4 for c in centers for a in p['quiet']),
                slow=len(slow), hits=sum(any(a <= c*1000 < b for c in centers)
                                         for a, b in slow),
                timing=timing(spans, 12, p['peaks'], flags))


def passes(rows):
    proposals = [r for r in rows if r['state'] == 'proposal']
    return (any(r['slow'] for r in proposals) and
            any(r['quiet'] and r['before'] == 'correct' for r in proposals) and
            all(r['hits'] == r['slow'] for r in rows) and
            all(r['after'] == ('correct' if r['before'] == 'correct' else 'withheld')
                for r in proposals))


if __name__ == '__main__':
    records = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = []
    for (digest, z, names), p in zip(sources(Path(sys.argv[1])/'s402-20261214'),
                                     records, strict=True):
        require(p['source'] == digest, 'pairing')
        results.append(assess(p, z.read(names[1]), names[0]))
    require(Counter(r['status'] for r in results) == Counter(stable=64, variable=14),
            'coverage')
    print(Counter((r['before'], r['after']) for r in results))
    print('pass', passes(results))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
