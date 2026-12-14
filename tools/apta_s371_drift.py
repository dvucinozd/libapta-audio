# SPDX-License-Identifier: Apache-2.0
"""Private development diagnostic for clock disagreement on S370 captures."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_rekordbox_grid import _f1
from apta_s341 import decode, read, require, sha, verify
from apta_s341_audit import delivery, flux, pulses
from apta_s366_capture import cohort
from apta_s370_capture import disputed
from apta_s370_phase import timing, frozen


def unwrap(times, period):
    # Keep one cycle count through the song, including gaps and short intervals.
    delta = np.diff(times)
    require(np.all(delta > 0), 'event order')
    return np.r_[0, np.cumsum(np.rint(delta / period))]


def analyze(grid, events, duration):
    a, b = events
    pair = timing(a, b, duration)
    grid = np.asarray(grid)
    period = float(np.median(np.diff(grid)))
    grid_step = (grid[-1]-grid[0])/(len(grid)-1)
    require(period > 0, 'bad grid')
    tracks = []
    summaries = []
    for times in events:
        t = np.asarray(times)
        x = unwrap(t, period)
        if len(t) < 2 or x[-1] == 0:
            return dict(pair=pair, verdict='unsupported')
        slope, origin = np.polyfit(x, t, 1)
        error = t - (origin + slope*x)
        tracks.append((t, x, error))
        summaries.append(dict(bpm=60000/slope, p90=np.percentile(abs(error), 90),
                              skipped=int(np.maximum(np.diff(x)-1, 0).sum()),
                              repeats=int(np.sum(np.diff(x) == 0))))
    blocks = []
    for start in range(0, len(grid)-15, 32):
        stop = min(start+32, len(grid))
        lo = grid[start]
        hi = grid[stop] if stop < len(grid) else duration
        local = []
        segments = []
        for t, x, error in tracks:
            mask = (t >= lo) & (t < hi)
            segments.append(t[mask].tolist())
            if mask.sum() < .8*(stop-start) or np.ptp(x[mask]) == 0:
                continue
            slope = np.polyfit(x[mask], t[mask], 1)[0]
            local.append(dict(bpm=60000/slope, residual=np.median(error[mask]),
                              offset=np.median(t[mask]-grid[0]-x[mask]*grid_step)))
        f1 = _f1(*segments)
        ok = len(local) == 2 and f1 >= .8 and abs(local[0]['bpm']-local[1]['bpm']) <= .5
        blocks.append(dict(ok=bool(ok), models=local, f1=f1))
    good = [r for r in blocks if r['ok']]
    verdict = 'unsupported'
    corr = None
    if pair['passed'] and len(good) >= max(3, .8*len(blocks)):
        residuals = np.array([[m['residual'] for m in r['models']] for r in good])
        if np.all(np.std(residuals, axis=0) > 1e-8):
            corr = np.corrcoef(residuals.T)[0, 1]
        verdict = 'uncertain'
        if all(s['p90'] <= 70 for s in summaries):
            verdict = 'constant compatible'
        elif all(s['p90'] > 70 for s in summaries) and corr is not None and corr >= .8:
            verdict = 'nonlinear'
    return dict(pair=pair, models=summaries, blocks=blocks, corr=corr, verdict=verdict)


def audio_check(env, times):
    times = np.asarray(times)
    mid = (times[:-1]+times[1:])/2
    on = pulses(env, times[:-1]).mean(0)
    off = pulses(env, mid).mean(0)
    return (on/np.maximum(off, 1e-12)).tolist()


def audit(base):
    verify(base)
    folder = base / 's370-20261214'
    data = (folder / 'scores.json').read_bytes()
    require(sha(data) == '5a0c83ac421f13892624f884c7df0f58db75e8412e762fa8ffcf90d4589eacc9',
            'S370 scores')
    data2 = (base / 's363-20261213/cases.json').read_bytes()
    require(sha(data2) == '47500eacda7f63b795a2487026aa2bd2502d979f51d14d5722a5e8c13ef730da',
            'S363 diagnostics')
    old = {r['index']: r for r in json.loads(data2)}
    controls = frozen(base / 's366-20261214',
                      'f9db6864ccd36c21a66b39de1b6d174b49a3b30962ca7c34ef81e58947d2c0e4', 17)
    cases = frozen(folder, 'fa28dfb6bcac99112d9dfc68c71b55684c791af357aa5e77dbcdbf765365617f', 9)
    rows = []
    for (i, item, row), cap, prior in zip(cohort(base)+disputed(base), controls+cases,
                                         json.loads(data), strict=True):
        require(row['pcm'] == cap['pcm'] and i == prior['index'], 'wrong pair')
        group = prior['group']
        grid = [t for t, _, _ in delivery(row['raw']).beats]
        events = [[round(t*1000) for t in cap[k][0]] for k in ('beat_this', 'madmom')]
        result = analyze(grid, events, row['n']/48)
        if group == 'remaining' and abs(old[i]['drift']) > old[i]['period']:
            group = 'drift'
            with tempfile.TemporaryDirectory() as tmp:
                env = flux(decode(item, row, Path(tmp)/'input.wav'))
            result['pulse_ratios'] = [audio_check(env, t) for t in [grid, *events]]
        rows.append(dict(group=group, index=i, **result))
    require(sum(r['group'] == 'drift' for r in rows) == 1, 'drift coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = audit(args.base)
    with args.output.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(Counter((r['group'], r['verdict']) for r in rows))
