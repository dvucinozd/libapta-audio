# SPDX-License-Identifier: Apache-2.0
"""Local attack timing from S380 bands only. Coordinates in hops."""
import json
from pathlib import Path
import sys
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s416_capture import item
from apta_s418_capture import groups


def peak(x, t, radius):
    lo = max(1, int(np.ceil(t-radius)))
    hi = min(len(x)-2, int(np.floor(t+radius)))
    hits = [i for i in range(lo, hi+1)
            if x[i] > 1 and x[i-1] < x[i] >= x[i+1]]
    return float(max(hits, key=x.__getitem__)-t) if hits else None


def repeat(pair):
    return (all(x is not None for pulse in pair for x in pulse) and
            abs((pair[1][1]-pair[1][0])-(pair[0][1]-pair[0][0])) <= 2+1e-10)


def window(bands, period):
    means = bands.mean(axis=0)
    if min(means) <= 0:
        return []
    x = bands/means
    combined = x.sum(axis=1)
    moment = combined @ np.exp(2j*np.pi*np.arange(len(x))/period)
    if abs(moment) <= 1e-12*combined.sum():
        return []
    origin = (np.angle(moment)/(2*np.pi) % 1)*period
    radius = min(.2*period, .080*48000/512)
    times = np.arange(origin, len(x), period)
    pairs = times[:len(times)//2*2].reshape(-1, 2)
    pairs = pairs[(pairs[:, 0]-radius >= 1) & (pairs[:, 1]+radius <= len(x)-2)]
    if not len(pairs):
        return []
    strength = combined[np.floor(pairs+.5).astype(int)].mean(axis=0)
    if strength[1] > strength[0]:
        pairs = pairs[:, ::-1]
    return [[[peak(channel, t, radius) for channel in x.T] for t in pair] for pair in pairs]


def inspect(bands, frames, value):
    count = max(1, frames//576000)
    def edge(i):
        return -(-frames*i//(count*512))
    return [window(bands[edge(i):edge(i+1)], 562500/(2*value)) for i in range(count)]


def capture(base, root, work):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    wav = work/'input.wav'
    data = {}
    for raw, old, z, names, rates in groups(base):
        decode(*item(root/'input.mp3', old, z.read(names[0])), wav)
        result = run([probe, wav])
        require(result.stdout.decode() == raw and old['pcm'] not in data, 'control')
        bands = np.frombuffer(result.stderr, '<f4').reshape(-1, 2).astype(float)
        n = old['n']
        require(bands.shape == (n//512+1, 2) and np.isfinite(bands).all(), 'geometry')
        data[old['pcm']] = {k: inspect(bands, n, v) for k, v in rates.items()}
        print(len(data), flush=True)
    require(len(data) == 77, 'coverage')
    return data


if __name__ == '__main__':
    base, mount = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    require(mount.parts[:2] == ('/', 'mnt'), 'drive')
    with tempfile.TemporaryDirectory(dir=mount) as tmp, tempfile.TemporaryDirectory() as work:
        data = capture(base, Path(tmp), Path(work))
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
