# SPDX-License-Identifier: Apache-2.0
"""Paired octave diagnostic restricted to 80–95 BPM and their doubles."""
import argparse
import json
from pathlib import Path
from statistics import median
import tempfile

import numpy as np

from apta_s341 import sha
from apta_s375_octave import bands
from apta_s386_capture import bound, capture_audio, pinned_packages


def packages(folder):
    return pinned_packages(folder, 32,
                           'b5f6f8607cf0033dd06b9aac0f1ca579750889f4a16f54fcbb574f07a74d3e24')


def evidence(x, *, interpolate=None):
    z = np.clip((x-x.mean(0))/np.maximum(x.std(0), 1e-12), -3, 3)
    z -= z.mean(0)
    # Linear autocorrelation. Normalize by the two overlapping energies.
    n = len(z)
    size = 1 << (2*n-1).bit_length()
    power = np.sum(abs(np.fft.rfft(z, n=size, axis=0))**2, axis=1)
    lags = np.arange(602 if interpolate is None else 617)
    energy = np.r_[0., np.cumsum(np.sum(z*z, axis=1))]
    norm = np.sqrt(np.maximum(0, energy[n-lags]*(energy[n]-energy[lags])))
    ac = np.fft.irfft(power, n=size)[lags]/np.maximum(norm, 1e-12)
    rates = np.arange(800, 951)/10
    query = 6000*np.array([1, 2, 4, 8])[:, None]/rates
    scores = np.interp(query, lags, ac) if interpolate is None else interpolate(query, ac)
    i = int(scores.mean(0).argmax())
    a, b, c, _ = scores[:, i]
    return float(rates[i]), float(2*b-a-c)


def decide(parts):
    rate = median(r for r, _ in parts)
    for factor, sign in ((2, 1), (1, -1)):
        votes = sum(abs(r-rate) <= .01*rate and sign*d >= .02 for r, d in parts)
        if votes >= 3:
            return round(100*factor*rate)
    return 0


def diagnostic(pcm):
    x = bands(pcm)
    changes = np.maximum(0, np.diff(x, axis=0))
    parts = [evidence(q) for q in np.array_split(changes, 4)]
    return dict(parts=parts, paired=decide(parts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'folder', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    control = bound(args.base/'s386-20261214/capture.json',
                    '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62')
    with tempfile.TemporaryDirectory() as work:
        records = capture_audio(args.base, packages(args.folder), Path(work),
                                exclude={r['pcm'] for r in json.loads(control)},
                                diagnostic=diagnostic)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
