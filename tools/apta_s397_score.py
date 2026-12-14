# SPDX-License-Identifier: Apache-2.0
"""Score S356 abstentions against verified Rekordbox clocks."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import read, require, verify
from apta_s341_audit import delivery
from apta_s375_score import references
from apta_s381_score import grade
from apta_s386_capture import bound
from apta_s387_capture import decide
from apta_s396_score import region


def label(value, target, truth, duration):
    outcome = grade(value, target, truth, duration)
    if outcome != 'wrong':
        return outcome
    if abs(2*value-target)*100 <= target:
        return 'half'
    if abs(value-2*target)*100 <= 2*target:
        return 'double'
    return 'other'


def score(base, records):
    verify(base)
    original = read(base/'s356-20261213/scored.json')
    rows = []
    for p, (r, truth), s in zip(records, references(base, 'full'), original, strict=True):
        require(p['pcm'] == r['pcm'], 'pairing')
        if delivery(r['raw']).bpm_x100:
            require(p == dict(pcm=r['pcm'], raw=r['raw']), 'changed bypass')
            continue
        require(p['paired'] == decide(p['parts']) and p['joint'] in (0, p['paired']),
                'proposal')
        target = round(s['tempo']*100)
        row = dict(region=region([(0, 6000000/target, 4)]))
        for key in ('paired', 'joint'):
            row[key] = label(p[key], target, truth, r['n']/48)
        rows.append(row)
    require(len(records) == 119 and len(rows) == 58, 'coverage')
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), data)
    for group in ('outside', 'edge', 'inside'):
        for key in ('paired', 'joint'):
            print(group, key, Counter(r[key] for r in results if r['region'] == group))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
