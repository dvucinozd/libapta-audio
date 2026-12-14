# SPDX-License-Identifier: Apache-2.0
"""S372 opt-in host tracker. No reference or model timestamps."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery, flux
from apta_s371_pulse import periodicity


def path(grid, reward, valid, period, duration):
    # State is displacement from the fixed grid, never wrapped modulo a beat.
    limit = int(period/5)
    offsets = 5*np.arange(-limit, limit+1)
    costs = .04*(offsets/period)**2
    radius = int(.04*period/5)
    jumps = np.arange(-radius, radius+1)
    penalty = (5*jumps/(.025*period))**2
    back = np.zeros((len(grid), len(offsets)), dtype=np.int16)
    values = np.zeros(len(offsets))
    for i, t in enumerate(grid):
        if i and valid[i]:
            windows = np.lib.stride_tricks.sliding_window_view(
                np.pad(values, radius, constant_values=-np.inf), len(jumps))
            options = windows-penalty
            idx = options.argmax(axis=1)
            back[i] = jumps[idx]
            values = options[np.arange(len(offsets)), idx]
        values += reward[i]-costs
        values[(t+offsets < 0) | (t+offsets >= duration)] = -np.inf
    state = int(values.argmax())
    require(np.isfinite(values[state]), 'no feasible path')
    states = np.empty(len(grid), dtype=int)
    for i in reversed(range(len(grid))):
        states[i] = state
        state += int(back[i, state])
    gain = (reward[np.arange(len(grid)), states]-reward[:, limit])[valid].mean()
    return offsets[states], float(gain)


def track(d, env, duration):
    if len(d.beats) < 96:
        return d, dict(reason='short')
    grid = np.array([t for t, _, _ in d.beats])
    bpm = d.bpm_x100/100
    period = 60000/bpm
    require(200 <= period <= 1500 and np.all(np.diff(grid) > 0), 'invalid baseline')
    centers = np.arange(len(env))*10+20
    blocks = []
    for i in range(0, len(grid)-15, 32):
        stop = min(i+32, len(grid))
        end = grid[stop] if stop < len(grid) else duration
        mask = (centers >= grid[i]) & (centers < end)
        result = periodicity(env[mask], bpm)
        blocks.append(result if result and result['peak'] >= .20 else None)
    rates = np.array([p['bpm'] for p in blocks if p])
    info = dict(blocks=len(blocks), supported=len(rates))
    if len(rates) < .70*len(blocks):
        return d, dict(info, reason='low support')
    if np.ptp(np.percentile(rates, [25, 75])) < .65 or np.median(abs(rates-bpm)) < .45:
        return d, dict(info, reason='rate gate')

    valid = np.zeros(len(grid), dtype=bool)
    z = np.zeros_like(env, dtype=float)
    for j, p in enumerate(blocks):
        if not p:
            continue
        i = j*32
        valid[i:i+32] = True
        end = grid[i+32] if i+32 < len(grid) else duration
        mask = (centers >= grid[i]) & (centers < end)
        x = env[mask]
        z[mask] = np.clip((x-x.mean())/max(x.std(), 1e-12), 0, 4)
    smooth = np.convolve(z, [.25, .5, .25], mode='same')
    limit = int(period/5)
    times = grid[:, None]+5*np.arange(-limit, limit+1)
    reward = np.interp(times, centers, smooth, left=0, right=0)
    reward[~valid] = 0
    delta, gain = path(grid, reward, valid, period, duration)
    info.update(gain=gain, spread=float(np.ptp(np.percentile(delta, [10, 90]))))
    if gain < .20 or info['spread'] < 100:
        return d, dict(info, reason='path gate')
    adjusted = grid+delta
    intervals = np.diff(adjusted)
    require(np.all(intervals > 0), 'non-monotone path')
    beats = tuple((int(t), p, round(6000000/int(step)))
                  for t, (_, p, _), step in zip(adjusted, d.beats, np.r_[intervals, intervals[-1]],
                                                strict=True))
    return replace(d, beats=beats), dict(info, reason='adapted')


def capture(base, tmp):
    verify(base)
    rows = []
    for _, item, row in songs(base):
        d = delivery(row['raw'])
        if not d.beats:
            continue
        env = flux(decode(item, row, tmp/'input.wav'))[:, 0]
        out, info = track(d, env, row['n']/48)
        rows.append(dict(pcm=row['pcm'], beats=out.beats, info=info))
        print(len(rows), flush=True)
    require(len(rows) == 52, 'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.base, Path(work))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
