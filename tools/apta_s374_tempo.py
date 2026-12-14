# SPDX-License-Identifier: Apache-2.0
"""Audio-only local tempo diagnostic. No reference or initial grid."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import flux
from apta_s373_capture import archive, DIGEST

HASHES = {
    'live': '35c5e0bbb405a5813360b1c7768c3eaad92a88120b6c947a94c5d7cddd8b6716',
    'music': '664fe93eeea2d23800c2ab7518e887d1ac6399ee148ea15a22c7640313455a7d',
    'baby': '7bc37d86780af729e597da30dea40915b36b28ccdd699c1869ec18c9b1adb45c',
}
RATES = np.arange(160, 1201)/4
PRIOR = .12*np.exp(-.5*(np.log(RATES/120)/.45)**2)


def inventory(base, name):
    data = (base/'s373-20261214'/(name+'-frozen.json')).read_bytes()
    require(sha(data) == HASHES[name], 'changed S373 inventory')
    return json.loads(data)


def evidence(x):
    z = np.clip((x-x.mean(0))/np.maximum(x.std(0), 1e-12), -3, 3)
    z -= z.mean(0)
    ac = np.zeros(601)
    for channel, weight in zip(z.T, (.7, .3), strict=True):
        ac += weight*np.correlate(channel, channel, 'full')[len(x)-1:len(x)+600]
    ac /= len(x)-np.arange(601)
    return sum(w*np.interp(6000*k/RATES, np.arange(601), ac)
               for k, w in enumerate((.4, .25, .1, .25), 1))


def peaks(values):
    maxima = np.flatnonzero((values >= np.r_[-np.inf, values[:-1]]) &
                            (values > np.r_[values[1:], -np.inf]))
    chosen = []
    for i in maxima[np.argsort(-values[maxima], kind='stable')]:
        rate = float(RATES[i])
        if all(max(rate, r) >= 1.05*min(rate, r) for r in chosen):
            chosen.append(rate)
            if len(chosen) == 3:
                break
    return chosen


def transitions():
    idx = np.arange(len(RATES))[:, None]+np.arange(-110, 111)
    bounded = idx.clip(0, len(RATES)-1)
    ratio = RATES[bounded]/RATES[:, None]
    valid = (idx == bounded) & (ratio <= 1.1) & (ratio >= 1/1.1)
    return bounded, np.where(valid, .12*(np.log(ratio)/.03)**2, np.inf)


def decode_run(scores, edges):
    if not scores:
        return []
    idx, penalty = edges
    total = scores[0]
    back = []
    axis = np.arange(len(total))
    for score in scores[1:]:
        options = total[idx]-penalty
        prev = options.argmax(1)
        back.append(idx[axis, prev])
        total = score+options[axis, prev]
    state = int(total.argmax())
    path = [float(RATES[state])]
    for step in reversed(back):
        state = step[state]
        path.append(float(RATES[state]))
    return path[::-1]


def estimate(env, frames):
    edges = transitions()
    rows, run = [], []

    def finish():
        for r, rate in zip(rows[len(rows)-len(run):], decode_run(run, edges), strict=True):
            r['path'] = rate
        run.clear()

    for start in range(0, frames-12*48000+1, 3*48000):
        pos = max(0, start//480-2)  # flux timestamps are window centers
        e = evidence(env[pos:start//480+1198])
        if e.max() < .10:
            finish()
            rows.append(dict(peaks=[], path=None))
        else:
            run.append(e+PRIOR)
            rows.append(dict(peaks=peaks(run[-1])))
    finish()
    return rows


def capture(base, work):
    result = {}
    for name in HASHES:
        folder = base/('s373-20261214' if name == 'live' else 's369-20261214')
        source = (archive(folder/'audio.zip', 'ccd7f437024807b1a52c0818aa0b7f06')
                  if name == 'live' else archive(folder/(name+'.zip'), DIGEST[name]))
        rows = []
        with source as z:
            for r in inventory(base, name):
                if not 60*48000 <= r['n'] <= 600*48000:
                    continue
                src = work/('input'+Path(r['path']).suffix)
                # WAV sources need a distinct destination.
                wav = work/'decoded.wav'
                src.write_bytes(z.read(r['path']))
                subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1',
                                '-i', str(src), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le',
                                str(wav)], timeout=90, check=True)
                with wave.open(str(wav)) as f:
                    pcm = f.readframes(f.getnframes())
                require(len(pcm) == r['n']*4 and sha(pcm) == r['pcm'], 'PCM mismatch')
                rows.append(dict(pcm=r['pcm'], windows=estimate(flux(pcm), r['n'])))
                print(name, len(rows), flush=True)
        result[name] = rows
    require(list(map(len, result.values())) == [34, 18, 20], 'coverage')
    return result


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
