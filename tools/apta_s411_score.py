# SPDX-License-Identifier: Apache-2.0
"""Score final centered retry outputs only after capture is frozen."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s406_capture import previous as controls
from apta_s409_capture import previous
from apta_s410_score import references
from apta_s411_capture import check, frozen, route


def classify(value, bpm):
    if not value:
        return 'absent'
    if bpm is None:
        return 'unknown'
    for label, scale in [('correct', 1), ('half', .5), ('double', 2)]:
        if abs(value-100*bpm*scale) <= bpm*scale:
            return label
    return 'other'


def passes(rows):
    counts = Counter(r['outcome'] for r in rows)
    return counts['correct'] > 0 and not set(counts).difference(('prior', 'absent', 'correct'))


def score(base, data):
    rows = []
    for p, old, sample, ref in zip(data, controls(base)+previous(base), frozen(base),
                                    references(base), strict=True):
        key, n, bpm, group, _ = ref
        require(p['pcm'] == old['pcm'] == sample['pcm'] == key and n == old['n'], 'pairing')
        expected = route(old['raw'], lambda: (p['raw'], p['lines']))
        require(p == dict(pcm=key, **expected), 'decision replay')
        arm = sample['arms']['center_prior']
        check(p, arm)
        if p['path'] == 'prior':
            require(group not in ('stable', 'unsupported'), 'bypass')
            rows.append(dict(group=group, outcome='prior'))
        else:
            require(group in ('stable', 'unsupported'), 'retry')
            rows.append(dict(group=group, path=p['path'],
                             first=classify(arm['scans'][0][-1]/10, bpm),
                             outcome=classify(delivery(p['raw']).bpm_x100, bpm)))
    require(Counter(r['group'] for r in rows if r['outcome'] != 'prior') ==
            Counter(stable=82, unsupported=16), 'coverage')
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), data)
    print(Counter(r['outcome'] for r in results), 'pass', passes(results))
    for group in ('stable', 'unsupported'):
        print(group, Counter((r['first'], r['path'], r['outcome'])
                             for r in results if r['group'] == group))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
