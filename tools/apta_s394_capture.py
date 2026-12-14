# SPDX-License-Identifier: Apache-2.0
"""Isolate fractional-lag sampling while replaying both frozen baselines."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile

import numpy as np

from apta_s341 import require, sha
from apta_s375_octave import bands
from apta_s386_capture import bound
from apta_s387_capture import evidence
from apta_s390_capture import analyze, capture
from apta_s393_capture import capture as speeds


def lanczos(query, ac):
    indices = np.floor(query).astype(int)[..., None] + np.arange(-15, 17)
    require(indices.min() >= 0 and indices.max() < len(ac), 'lag bounds')
    delta = query[..., None] - indices
    weights = np.sinc(delta) * np.sinc(delta/16)
    return (weights * ac[indices]).sum(-1) / weights.sum(-1)


def precise(x):
    return evidence(x, interpolate=lanczos)


def paired(x):
    return dict(**analyze(x), revised=analyze(x, evidence=precise))


def pulses():
    rows = []
    for bpm in (176, 179, 180, 181, 186):
        p = 120/bpm
        for width in (.01, .02):
            for j in range(16):
                d = (np.arange(0, 40, .01) + j*.01/16 + p/2) % p - p/2
                x = np.exp(-.5*(d/width)**2)[:, None]
                rows.append(dict(bpm=bpm, width=width, offset=j, linear=evidence(x),
                                 revised=precise(x)))
    return rows


def replay(rows, original):
    controls = [{k: v for k, v in r.items() if k != 'revised'} for r in rows]
    require(json.dumps(controls, allow_nan=False) == json.dumps(original, allow_nan=False),
            'control capture mismatch')


def music(base, folder, work):
    old = base/'s390-20261214'
    variants = speeds(base, folder, work, analyzer=paired)
    replay(variants, json.loads(bound(base/'s393-20261214/capture.json',
           '3346149d563abc61a2803730faeae2feb8476460c8c11fb82f2c85be19c3e7bd')))
    print('20 speed controls identical', flush=True)
    cohorts = capture(base, old, work, diagnostic=lambda pcm: paired(bands(pcm)))
    prior = json.loads(bound(old/'capture.json',
                       '33dd298ef615e56adb5d1ba962a6a1267a33e0279799ba92fc3a905259485d05'))
    for rows, baseline in zip(cohorts, prior, strict=True):
        replay(rows, baseline)
    return [variants, *cohorts]


if __name__ == '__main__':
    if sys.argv[1:] == ['--pulses']:
        result = pulses()
        for key in ('linear', 'revised'):
            print(key, Counter((r['bpm'], 'fast' if r[key][1] > 0 else 'slow')
                               for r in result if abs(r[key][1]) >= .02))
        output = Path('pulses.json')
    else:
        with tempfile.TemporaryDirectory() as tmp:
            result = music(Path(sys.argv[1]), Path(sys.argv[2]), Path(tmp))
        output = Path('capture.json')
    with output.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print(sha(output.read_bytes()))
