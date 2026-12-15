# SPDX-License-Identifier: Apache-2.0
"""Freeze local votes without chart access."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s370_phase import frozen
from apta_s409_capture import previous
from apta_s412_models import addition, archived
from apta_s413_intervals import MANIFEST, MODELS


LEVELS = {'half': .5, 'original': 1, 'double': 2}


def vote(t, width, bpm):
    if len(t) < 6 or t[-1]-t[0] < width/2:
        return 'missing'
    rate = 60/np.polyfit(np.arange(len(t)), t, 1)[0]
    for key, factor in LEVELS.items():
        target = bpm*factor
        if abs(rate-target) <= .01*target:
            return key
    return 'outside'


def joint(a, b):
    if 'missing' in (a, b):
        return 'missing'
    if 'outside' in (a, b):
        return 'outside'
    return a if a == b else 'conflict'


def majority(votes):
    counts = Counter(votes)
    return next((k for k in LEVELS if 2*counts[k] > len(votes)), 'abstain')


def inspect(streams, duration, bpm):
    require(len(streams) == 2 and duration > 0 and bpm > 0, 'geometry')
    n = max(1, int(duration//12))
    edges = np.linspace(0, duration, n+1)
    votes = []
    for times in streams:
        x = np.asarray(times)
        require(np.isfinite(x).all() and (np.diff(x) > 0).all(), 'events')
        idx = np.searchsorted(x, edges)
        votes.append([vote(x[i:j], duration/n, bpm) for i, j in zip(idx, idx[1:])])
    paired = [joint(a, b) for a, b in zip(*votes, strict=True)]
    return dict(votes=votes, paired=paired, decision=majority(paired))


def capture(base):
    cases = frozen(Path.cwd(), MANIFEST, 34)
    inputs = ((a, b) for a, b in zip(previous(base), archived(base)[94:], strict=True)
              if addition(a, b))
    rows = []
    for case, (old, new) in zip(cases, inputs, strict=True):
        require(case['pcm'] == old['pcm'], 'order')
        value = delivery(new['raw']).bpm_x100
        result = inspect([case[k][0] for k in MODELS], old['n']/48000, value/100)
        rows.append(dict(pcm=case['pcm'], value=value, **result))
    require(len({r['pcm'] for r in rows}) == 34, 'coverage')
    return rows


if __name__ == '__main__':
    rows = capture(Path(sys.argv[1]))
    path = Path(sys.argv[2])
    with path.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(path.read_bytes()))
