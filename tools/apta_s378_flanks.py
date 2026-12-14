# SPDX-License-Identifier: Apache-2.0
"""Private beat and subdivision evidence outside frozen S377 gap regions."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import flux
from apta_s373_capture import archive, DIGEST
from apta_s374_tempo import inventory, HASHES
from apta_s375_octave import extract
from apta_s377_stability import previous


def frozen(base):
    data = (base/'s377-20261214/capture.json').read_bytes()
    require(sha(data) == 'f1189ba8d3ef1b842f55519f03fdd8d7244f02390099b6dad47f9d3d43a32813',
            'S377 changed')
    return json.loads(data)


def runs(path):
    i = 0
    while i < len(path):
        if path[i] is not None:
            i += 1
            continue
        j = i+1
        while j < len(path) and path[j] is None:
            j += 1
        yield i, j
        i = j


def profile(env, start, bpm):
    # Flux frame centres are 20 ms after the start of each FFT window.
    z = (env-env.mean(0))/np.maximum(env.std(0), 1e-12)
    strength = np.clip(z, 0, 4) @ np.array([.7, .3])
    peaks = np.lib.stride_tricks.sliding_window_view(strength, 7).max(1)
    period = 6000/bpm

    def pulses(phase):
        first = int(np.ceil((start+5)/period-phase))
        last = int(np.floor((start+len(peaks)+4)/period-phase))
        ticks = np.arange(first, last+1)
        idx = np.rint((ticks+phase)*period-start-5).astype(int)
        return peaks[idx]

    candidates = [pulses(i/64) for i in range(64)]
    best = int(np.argmax([v.mean() for v in candidates]))
    beats = candidates[best]
    a, b = beats[::2].mean(), beats[1::2].mean()
    return dict(phase=best/64, count=len(beats), strength=float(beats.mean()),
                parity=float(min(a, b)/max(a, b, 1e-12)),
                midpoint=float(pulses(best/64+.5).mean()/max(beats.mean(), 1e-12)))


def vetoes(sides, neighbors, median):
    flags = set()
    for side in sides:
        if side is None:
            flags.add('edge')
            continue
        if side['count'] < 6 or side['strength'] < .65:
            flags.add('weak')
        if side['parity'] < .60:
            flags.add('alternating')
        if side['midpoint'] > .75:
            flags.add('subdivision')
    if all(s is not None for s in sides):
        delta = abs(sides[0]['phase']-sides[1]['phase'])
        if min(delta, 1-delta) > .18:
            flags.add('phase')
    if any(v is not None and abs(v-median) > .01*median for v in neighbors):
        flags.add('rate')
    return sorted(flags)


def inspect(pcm, path, median):
    def flank(t):
        # t in centiseconds. Slice PCM before FFT to exclude gap samples.
        if t < 0 or (t+1200)*1920 > len(pcm):
            return None
        return profile(flux(pcm[t*1920:(t+1200)*1920]), t, median)

    records = []
    for i, j in runs(path):
        sides = [flank(i*300-1200), flank((j-1)*300+1200)]
        neighbors = [path[i-1] if i else None, path[j] if j < len(path) else None]
        flags = vetoes(sides, neighbors, median)
        records.append(dict(start=i, stop=j, sides=sides, veto=flags))
    return records


def capture(base, work):
    verify(base)
    before, proposed = previous(base), frozen(base)
    records = []
    for name in (*HASHES, 'full'):
        if name == 'full':
            inputs = [(item, r) for _, item, r in songs(base)]
        else:
            inputs = [(None, r) for r in inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
        for (item, r), p, old in zip(inputs, proposed[name], before[name], strict=True):
            require(r['pcm'] == p['pcm'] == old['pcm'], 'wrong track')
            if p.get('status') != 'fill':
                continue
            if name == 'full':
                pcm = decode(item, r, work/'input.wav')
            else:
                folder = base/('s373-20261214' if name == 'live' else 's369-20261214')
                source = (archive(folder/'audio.zip', 'ccd7f437024807b1a52c0818aa0b7f06')
                          if name == 'live' else archive(folder/(name+'.zip'), DIGEST[name]))
                with source as z:
                    pcm = extract(z, r['path'])
            require(sha(pcm) == r['pcm'] and len(pcm) == r['n']*4, 'PCM mismatch')
            records.append(dict(pcm=p['pcm'], runs=inspect(pcm, old['paths'], p['median'])))
            print(len(records), flush=True)
    require(len(records) == 26, 'coverage')
    return records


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
