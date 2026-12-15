# SPDX-License-Identifier: Apache-2.0
"""Compare event clocks without chart or tempo labels."""
from bisect import bisect_left, bisect_right
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s370_phase import frozen
from apta_s413_intervals import MANIFEST, near, steady


def spans(beats):
    d = [v-u for u, v in zip(beats, beats[1:])]
    blocks = [steady(d[i:i+8]) for i in range(len(d)-7)]
    candidates = [(i, a, b) for i, (a, b) in enumerate(zip(blocks, blocks[8:])) if a and b]
    used = set()
    for i, a, b in candidates:
        if near(max(a, b), 2*min(a, b)):
            used.update(range(i, i+16))
            yield 'switch', i, a, b
    for i, a, b in candidates:
        if near(b, a) and used.isdisjoint(range(i, i+16)):
            used.update(range(i, i+16))
            yield 'control', i, a, b


def aligned(queries, targets, period):
    if len(queries) < 3:
        return None
    hits = 0
    for t in queries:
        j = bisect_left(targets, t)
        hits += any(abs(u-t) <= .1*period for u in targets[max(0, j-1):j+1])
    return hits*5 >= 4*len(queries)


def compare(bt, mm, lo, hi, a, b):
    if not b:
        return 'unsupported'
    if near(b, a):
        level = 'same'
    elif near(b, 2*a):
        level = 'slower'
    elif near(b, a/2):
        level = 'faster'
    else:
        return 'other'
    q, target = (mm, bt) if level == 'slower' else (bt, mm)
    hit = aligned(q[bisect_left(q, lo):bisect_right(q, hi)], target, min(a, b))
    if hit is None:
        return 'unsupported'
    return level + (' aligned' if hit else ' offset')


def window(bt, mm, mids, periods, i, a, b):
    lo, cut, hi = bt[i], bt[i+8], bt[i+16]
    l, m, r = [bisect_left(mids, t) for t in (lo, cut, hi)]
    x = steady(periods[l:m]) if m-l >= 3 else None
    y = steady(periods[m:r]) if r-m >= 3 else None
    j = bisect_right(mm, cut)
    right = mm[j:bisect_right(mm, hi)]
    if not x or not y or not j or len(right) < 3:
        state = 'unsupported'
    elif not near(y, x) or not near(periods[j-1], x):
        state = 'period'
    else:
        hits = sum(abs(t-mm[j-1]-k*x) <= .1*x for k, t in enumerate(right, 1))
        state = 'continuous' if hits*5 >= 4*len(right) else 'phase'
    return dict(state=state, left=compare(bt, mm, lo, cut, a, x),
                right=compare(bt, mm, cut, hi, b, y))


def inspect(bt, mm):
    mids = [(a+b)/2 for a, b in zip(mm, mm[1:])]
    periods = [b-a for a, b in zip(mm, mm[1:])]
    return [dict(kind=kind, index=i, **window(bt, mm, mids, periods, i, a, b))
            for kind, i, a, b in spans(bt)]


def capture():
    return [dict(pcm=c['pcm'], spans=inspect(c['beat_this'][0], c['madmom'][0]))
            for c in frozen(Path.cwd(), MANIFEST, 34)]


if __name__ == '__main__':
    path = Path(sys.argv[1])
    with path.open('x') as out:
        json.dump(capture(), out, allow_nan=False)
    print(sha(path.read_bytes()))
