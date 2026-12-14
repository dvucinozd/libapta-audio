# SPDX-License-Identifier: Apache-2.0
"""Host-only held-quarter support for filling missing local rates."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery, flux
from apta_s373_capture import archive, DIGEST
import apta_s374_tempo as tempo
from apta_s375_octave import extract


def local_rates(env, frames):
    rates = []
    for start in range(0, frames-12*48000+1, 3*48000):
        pos = start//480
        scores = tempo.evidence(env[max(0, pos-2):pos+1198])
        if scores.max() >= .10:
            rates.append(float(tempo.RATES[np.argmax(scores+tempo.PRIOR)]))
    return rates


def held_rate(groups, held):
    others = [g for i, g in enumerate(groups) if i != held and g]
    values = [v for g in others for v in g]
    return float(np.median(values)) if len(others) >= 2 and len(values) >= 4 else None


def confirmation(x, bpm):
    offsets = np.arange(-16, 17)
    scores = []
    for offset in offsets:
        rate = bpm*(1+offset*.0025)
        score = 0.
        for cycles in (4, 8):
            lag = cycles*6000/rate
            k = int(lag)
            require(len(x) > k+2, 'short quarter')
            a = x[:-k-1]
            b = x[k:-1]+(lag-k)*(x[k+1:]-x[k:-1])
            a = a-a.mean()
            b -= b.mean()
            norm = np.linalg.norm(a)*np.linalg.norm(b)
            if norm:
                score += .5*np.dot(a, b)/norm
        scores.append(score)
    best = int(np.argmax(scores))
    return bool(scores[best] >= .10 and abs(offsets[best]) <= 4)


def support(pcm, median):
    bounds = [len(pcm)//4*i//4 for i in range(5)]
    envs = [flux(pcm[4*a:4*b]) for a, b in zip(bounds, bounds[1:])]
    groups = [local_rates(env, b-a) for env, a, b in zip(envs, bounds, bounds[1:])]
    votes = []
    for i, env in enumerate(envs):
        rate = held_rate(groups, i)
        votes.append(rate is not None and abs(rate-median) <= .01*median and
                     confirmation(env[:, 0], rate))
    return votes


def decide(paths, duration, check):
    observed = np.array([v for v in paths if v is not None])
    median = float(np.median(observed)) if len(observed) else None
    votes = []
    if len(observed) >= 6 and np.mean(abs(observed-median) <= .01*median) >= .7:
        votes = check(median)
    present = np.array([v is not None for v in paths])
    quarter = ((np.arange(len(paths))*3000+6000)*4/duration).astype(int)
    covered = present.mean() >= .8 and all(
        np.any(quarter == q) and present[quarter == q].mean() >= .7 for q in range(4))
    if sum(votes) >= 3 and not present.all():
        status = 'fill'
        out = [median if p is None else p for p in paths]
    elif covered:
        status, out = 'retain', paths
    else:
        status, out = 'unknown', [None]*len(paths)
    return dict(status=status, votes=votes, median=median, out=out)


def route(row, old, load):
    require(row['pcm'] == old['pcm'], 'wrong track')
    if delivery(row['raw']).bpm_x100:
        require(row['raw'] == old['raw'], 'changed baseline')
        return dict(pcm=row['pcm'], raw=row['raw'])

    def check(median):
        pcm = load()
        require(len(pcm) == row['n']*4 and sha(pcm) == row['pcm'], 'wrong PCM')
        return support(pcm, median)

    return dict(pcm=row['pcm'], **decide(old['paths'], row['n']/48, check))


def previous(base):
    data = (base/'s375-20261214/capture.json').read_bytes()
    require(sha(data) == '1048004d71facde65c660e74870c597686a43eab860122d1bf8b0b4ef3ef9705',
            'S375 mismatch')
    return json.loads(data)


def capture(base, work):
    verify(base)
    require(sha(Path(tempo.__file__).read_text().encode()) ==
            'eb2ed18ffe30b1956657ba53db1fe5e56464578e4ac612d1be851172e6322bfc',
            'S374 changed')
    old = previous(base)
    grouped = {}
    for name in tempo.HASHES:
        folder = base/('s373-20261214' if name == 'live' else 's369-20261214')
        source = (archive(folder/'audio.zip', 'ccd7f437024807b1a52c0818aa0b7f06')
                  if name == 'live' else archive(folder/(name+'.zip'), DIGEST[name]))
        rows = [r for r in tempo.inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
        grouped[name] = []
        with source as z:
            for r, prev in zip(rows, old[name], strict=True):
                grouped[name].append(route(r, prev, lambda: extract(z, r['path'])))
        print(name, len(grouped[name]), flush=True)
    grouped['full'] = []
    for (_, item, r), prev in zip(songs(base), old['full'], strict=True):
        grouped['full'].append(route(r, prev, lambda: decode(item, r, work/'input.wav')))
        print('full', len(grouped['full']), flush=True)
    return grouped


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
