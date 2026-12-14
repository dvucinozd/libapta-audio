# SPDX-License-Identifier: Apache-2.0
"""Exploratory PCM periodicity cross-check. Keep S371 verdicts frozen."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_rekordbox_grid import read_reference
from apta_s341 import decode, local, require, sha, verify
from apta_s341_audit import delivery, flux
from apta_s370_capture import disputed


def periodicity(x, bpm):
    rates = np.arange(np.ceil(95*bpm), np.floor(105*bpm)+1)/100
    lags = 48000/rates  # eight beats at 100 Hz
    n = len(x)-int(lags.max())-1
    if n < 2:
        return None
    a = x[:n]-x[:n].mean()
    energy = np.linalg.norm(a)
    if not energy:
        return None
    windows = np.lib.stride_tricks.sliding_window_view(x, n)
    best = None
    for start in range(0, len(lags), 64):
        lag = lags[start:start+64]
        i = lag.astype(int)
        b = windows[i]+(lag-i)[:, None]*(windows[i+1]-windows[i])
        b -= b.mean(axis=1, keepdims=True)
        norm = energy*np.linalg.norm(b, axis=1)
        scores = np.divide(b@a, norm, out=np.full_like(norm, -np.inf), where=norm > 0)
        j = int(scores.argmax())
        if np.isfinite(scores[j]) and (best is None or scores[j] > best['peak']):
            best = dict(bpm=rates[start+j], peak=scores[j])
    return best


def check(base, scores):
    verify(base)
    data = scores.read_bytes()
    require(sha(data) == '5249addabd1f7aaa8a9008aef41422e3417c64233bef4308512c015c3ee5e028',
            'S371 scores')
    case, = [r for r in json.loads(data) if r['group'] == 'drift']
    (_, item, row), = [r for r in disputed(base) if r[0] == case['index']]
    d = delivery(row['raw'])
    with tempfile.TemporaryDirectory() as tmp:
        env = flux(decode(item, row, Path(tmp)/'input.wav'))[:, 0]
    centers = np.arange(len(env))*10+20
    bpm = d.bpm_x100/100
    probes = []
    for start in range(0, len(d.beats)-15, 32):
        lo = d.beats[start][0]
        hi = d.beats[start+32][0] if start+32 < len(d.beats) else row['n']/48
        probes.append(periodicity(env[(centers >= lo) & (centers < hi)], bpm))
    dat = local(item['dat']).read_bytes()
    require(sha(dat) == row['dat'], 'reference changed')
    ref = read_reference(dat, row['n'], 48000)
    pairs = [(p, b) for p, b in zip(probes, case['blocks'], strict=True) if b['ok']]
    require(all(p is not None for p, _ in pairs), 'missing PCM estimate')
    pcm = np.array([p['bpm'] for p, _ in pairs])
    rates = np.array([[m['bpm'] for m in b['models']] for _, b in pairs])
    mean = rates.mean(axis=1)
    errors = {k: abs(pcm-v) for k, v in [('local', mean), ('grid', bpm),
                                         ('dat', ref.bpm_x100/100)]}
    return dict(blocks=len(pairs), estimates=probes, pcm_range=[pcm.min(), pcm.max()],
                mean_range=[mean.min(), mean.max()], model_corr=np.corrcoef(rates.T)[0, 1],
                pcm_corr=np.corrcoef(pcm, mean)[0, 1],
                mae={k: v.mean() for k, v in errors.items()},
                median={k: np.median(v) for k, v in errors.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('scores', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = check(args.base, args.scores)
    with args.output.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print({k: v for k, v in result.items() if k != 'estimates'})
