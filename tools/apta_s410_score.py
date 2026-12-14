# SPDX-License-Identifier: Apache-2.0
"""Separate first-scan matches from reference-assisted top-three coverage."""
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import reference
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s405_score import clocks
from apta_s406_capture import previous as controls
from apta_s406_score import bounds, reachable
from apta_s408_capture import packages
from apta_s409_capture import previous
from apta_s410_capture import ARMS


def assess(arm, n, bpm):
    scans = arm['scans']
    for lag, lo, hi, index, tempo in scans:
        require([lo, hi] == bounds(n, lag) and (lo <= index <= hi or not index and not tempo),
                'scan geometry')
    row = dict(admit=arm['admit'], floor=median(arm['scores']))
    if bpm is not None:
        hit = next((i for i, s in enumerate(scans, 1)
                    if abs(s[-1]-1000*bpm) <= 10*bpm), 0)
        row.update(access=bool(scans and reachable(n, scans[0][0], bpm)), hit=hit,
                   passed=bool(arm['admit'] and hit == 1 and 40000 <= scans[0][-1] <= 300000))
    return row


def references(base):
    old = json.loads(bound(base/'s406-20261214/scores.json',
                     'cd1b2938493da4191efa26cc7a19f6826b745b399c3234b340ee847dbf3ea3ed'))
    refs = ((p, name, ref) for p, name, ref in clocks(base, original(base))
            if decision(p)[0] == 'prior')
    for (p, name, ref), trace, r in zip(refs, controls(base), old, strict=True):
        require(p['pcm'] == trace['pcm'], 'control order')
        n = trace['n']
        if name == 'DAT':
            bpm = ref/100
        else:
            _, pts = reference(*ref, n/48)
            bpm = 60000/pts[0][1] if pts else None
        yield p['pcm'], n, bpm, r['label'], r
    old = json.loads(bound(base/'s409-20261214/scores.json',
                     'e3e2a8c60a8915beae011fe90dc5dd1cc4229f70515e1451a84f4c9e0cda5384'))
    for p, (digest, z, names), r in zip(previous(base), packages(base), old, strict=True):
        require(p['source'] == digest, 'source')
        status, pts = reference(z.read(names[1]), names[0], p['n']/48)
        require(status == r['status'], 'support')
        yield p['pcm'], p['n'], 60000/pts[0][1] if pts else None, r['group'], r


def evaluate(base, data):
    rows = []
    for p, (key, n, bpm, group, old) in zip(sum(data, []), references(base), strict=True):
        require(p['pcm'] == key and (bpm is None) == (group in ('unknown', 'unsupported')),
                'pairing')
        arms = {k: assess(p['arms'][k], n//512+1, bpm) for k in ARMS}
        if 'hit' in old:
            require(arms['native']['hit'] == old['hit'], 'baseline')
        rows.append(dict(group=group, arms=arms))
    return rows


def summary(rows, arm):
    pairs = [(r['arms']['native']['passed'], r['arms'][arm]) for r in rows]
    return dict(access=sum(a['access'] for _, a in pairs),
                first=sum(a['hit'] == 1 for _, a in pairs),
                admitted_hits=sum(a['passed'] for _, a in pairs),
                top3=sum(bool(a['hit']) for _, a in pairs),
                weak=sum(not a['admit'] for _, a in pairs),
                gained=sum(not b and a['passed'] for b, a in pairs),
                lost=sum(b and not a['passed'] for b, a in pairs),
                floor=round(median(a['floor'] for _, a in pairs), 4))


if __name__ == '__main__':
    rows = evaluate(Path(sys.argv[1]), json.loads(bound(Path(sys.argv[2]), sys.argv[3])))
    for group in ('stable', 'correct', 'disputed', 'delivered'):
        subset = [r for r in rows if r['group'] == group]
        for arm in ARMS:
            print(group, len(subset), arm, summary(subset, arm))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(rows, out, allow_nan=False)
