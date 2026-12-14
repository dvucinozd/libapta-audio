# SPDX-License-Identifier: Apache-2.0
"""Frozen host diagnostic for S341 abstentions. No tempo labels."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery, flux
from apta_s373_capture import archive, DIGEST
import apta_s374_tempo as tempo

FACTORS = np.array([.5, 1., 2.])


def bands(pcm):
    x = np.frombuffer(pcm, '<i2').reshape(-1, 2).mean(axis=1)
    frames = np.lib.stride_tricks.sliding_window_view(x, 1920)[::480]
    win = np.hanning(1920)
    edges = np.array([1, 4, 10, 20, 40, 80, 160, 320, 640])
    out = []
    for i in range(0, len(frames), 512):
        power = abs(np.fft.rfft(frames[i:i+512]*win))**2
        means = np.add.reduceat(power, edges, axis=1)[:, :-1]/np.diff(edges)
        out.append(np.log1p(np.sqrt(means)))
    return np.concatenate(out)


def evidence(x, rate):
    z = np.clip((x-x.mean(0))/np.maximum(x.std(0), 1e-12), -3, 3)
    z -= z.mean(0)
    rates = rate*FACTORS
    prior = .15*np.exp(-.5*(np.log(rates/115)/.4)**2)
    result = prior.copy()
    for i, bpm in enumerate(rates):
        if not 40 <= bpm <= 300:
            prior[i] = result[i] = -1
            continue
        for cycles, weight in ((1, .2), (2, .3), (4, .5)):
            lag = cycles*6000/bpm
            k = int(lag)
            n = len(z)-k-1
            a = z[:n]
            b = z[k:-1]+(lag-k)*(z[k+1:]-z[k:-1])
            norm = np.linalg.norm(a)*np.linalg.norm(b)
            if norm:
                result[i] += weight*np.sum(a*b)/norm
    return prior, result


def decide(scores):
    middle = np.median(scores, axis=0)
    best = int(middle.argmax())
    if np.any(scores[:, best] == -1):
        return None, 'range'
    if middle[best]-np.sort(middle)[-2] < .03:
        return None, 'margin'
    if np.mean(scores.argmax(axis=1) == best) < .6:
        return None, 'votes'
    return float(FACTORS[best]), 'selected'


def fallback(pcm, paths, duration):
    present = np.array([v is not None for v in paths])
    quarter = ((np.arange(len(paths))*3000+6000)*4/duration).astype(int)
    if present.mean() < .8 or any(not np.any(quarter == q) or
                                  present[quarter == q].mean() < .7 for q in range(4)):
        return dict(prior=None, factor=None, reason='coverage')
    env = bands(pcm)
    scores = np.array([evidence(env[max(0, 300*i-2):300*i+1198], rate)
                       for i, rate in enumerate(paths) if rate is not None])
    prior, _ = decide(scores[:, 0])
    factor, reason = decide(scores[:, 1])
    return dict(prior=prior, factor=factor, reason=reason)


def route(row, load, windows=None):
    if delivery(row['raw']).bpm_x100:
        return dict(pcm=row['pcm'], raw=row['raw'])
    pcm = load()
    require(len(pcm) == row['n']*4 and sha(pcm) == row['pcm'], 'wrong PCM')
    if windows is None:
        windows = tempo.estimate(flux(pcm), row['n'])
    paths = [w['path'] for w in windows]
    return dict(pcm=row['pcm'], paths=paths, **fallback(pcm, paths, row['n']/48))


def extract(z, name):
    return subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1',
                           '-i', 'pipe:0', '-ar', '48000', '-ac', '2', '-f', 's16le', '-'],
                          input=z.read(name), capture_output=True, check=True, timeout=90).stdout


def capture(base, work):
    verify(base)
    require(sha(Path(tempo.__file__).read_text().encode()) ==
            'eb2ed18ffe30b1956657ba53db1fe5e56464578e4ac612d1be851172e6322bfc',
            'S374 code changed')
    data = (base/'s374-20261214/capture.json').read_bytes()
    require(sha(data) == '9f7cb3dbd6db8a24d37bd7aa340317f976e845e77469cde8a34ed741b249e010',
            'S374 changed')
    frozen = json.loads(data)
    groups = {}
    for name in tempo.HASHES:
        folder = base/('s373-20261214' if name == 'live' else 's369-20261214')
        source = (archive(folder/'audio.zip', 'ccd7f437024807b1a52c0818aa0b7f06')
                  if name == 'live' else archive(folder/(name+'.zip'), DIGEST[name]))
        rows = [r for r in tempo.inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
        groups[name] = []
        with source as z:
            for r, old in zip(rows, frozen[name], strict=True):
                require(r['pcm'] == old['pcm'], 'wrong path')
                groups[name].append(route(r, lambda: extract(z, r['path']), old['windows']))
                print(name, len(groups[name]), flush=True)
    groups['full'] = []
    for _, item, r in songs(base):
        groups['full'].append(route(r, lambda: decode(item, r, work/'input.wav')))
        print('full', len(groups['full']), flush=True)
    require(len(groups['full']) == 119, 'coverage')
    return groups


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
