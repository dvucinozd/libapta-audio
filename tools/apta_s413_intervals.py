# SPDX-License-Identifier: Apache-2.0
"""Describe frozen beat streams without opening chart labels."""
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

from apta_s341 import require, sha
from apta_s370_phase import frozen
from apta_s379_score import rate
from apta_s409_capture import previous
from apta_s412_models import addition, archived


MANIFEST = 'f2119bd75400e925ee9e7a7b0ebfa15386b18649d0b399128472f4cb590fcc1f'
MODELS = ('beat_this', 'madmom')


def near(value, target):
    return .9 * target <= value <= 1.1 * target


def steady(block):
    m = median(block)
    return m if all(near(v, m) for v in block) else None


def inspect(events, duration):
    require(duration > 0 and len(events) >= 2 and np.isfinite(events).all()
            and all(a < b for a, b in zip(events, events[1:])), 'events')
    d = [b-a for a, b in zip(events, events[1:])]
    blocks = [steady(d[i:i+8]) for i in range(len(d)-7)]
    switch = any(a and b and near(max(a, b), 2*min(a, b))
                 for a, b in zip(blocks, blocks[8:]))
    drift = False
    for i in range(len(blocks)-24):
        seq = blocks[i:i+25:8]
        if all(seq):
            steps = [(b-a)/a for a, b in zip(seq, seq[1:])]
            if ((min(steps) > 0 or max(steps) < 0) and max(map(abs, steps)) <= .04
                    and abs(seq[-1]-seq[0]) >= .04*seq[0]):
                drift = True
                break

    gaps, splits = set(), set()
    for width in (1, 2):
        for i in range(4, len(d)-width-3):
            m = steady(d[i-4:i] + d[i+width:i+width+4])
            if not m:
                continue
            if width == 1 and near(d[i], 2*m):
                gaps.add(i)
            if (width == 2 and near(d[i]+d[i+1], m)
                    and all(.25*m <= v <= .75*m for v in d[i:i+2])):
                splits.add(i+1)
    copy = []
    for i, t in enumerate(events):
        if i not in splits:
            copy.append(t)
        if i in gaps:
            copy.append(t+d[i]/2)
    return dict(gap=len(gaps), split=len(splits), switch=switch, drift=drift,
                before=rate(events, duration), after=rate(copy, duration))


def capture(base):
    cases = frozen(Path.cwd(), MANIFEST, 34)
    inputs = (a for a, b in zip(previous(base), archived(base)[94:], strict=True)
              if addition(a, b))
    rows = []
    for case, old in zip(cases, inputs, strict=True):
        require(case['pcm'] == old['pcm'], 'PCM')
        duration = old['n']/48000
        rows.append(dict(pcm=case['pcm'], n=old['n'],
                         streams=[inspect(case[k][0], duration) for k in MODELS]))
    require(len({r['pcm'] for r in rows}) == 34, 'coverage')
    return rows


if __name__ == '__main__':
    rows = capture(Path(sys.argv[1]))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(rows, stream, allow_nan=False)
    print(sha(out.read_bytes()))
