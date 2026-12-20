# SPDX-License-Identifier: Apache-2.0
"""Label-free local phase diagnostics on pinned S341 onset evidence."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import require, sha, verify
from apta_s374_tempo import PRIOR, RATES
from apta_s380_capture import estimate, native_evidence
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s405_trace import branch
from apta_s429_capture import identity, inputs, prior
from apta_s455_capture import EXE
from apta_s459_supplied import decode

ENV = '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887'
SOURCES = '169adc10370187afdf16bc3380c6dfb47210ed286dff4b21691eaf8a90ce098d'
REPLAY = '23aa9fe5db2979e5d72d1ed6315f49963f6b7c1d972afea7c861f8014bbd6e20'
KERNEL = [.00443186, .05399113, .24197145, .39894348, .24197145, .05399113, .00443186]


def fold(bins, first, bpm):
    if not bpm:
        return None
    period = 5625/bpm
    n = int(period+.5)
    x = ((np.arange(len(bins))+first)/period % 1)*n
    lo = x.astype(int)
    frac = x-lo

    def scatter(v):
        return (np.bincount(lo % n, (1-frac)*v, minlength=n) +
                np.bincount((lo+1) % n, frac*v, minlength=n))

    weights = scatter(1).clip(min=1e-9)
    profile = np.zeros(n)
    for channel in bins.T:
        band = scatter(channel)/weights
        if band.mean() > 0:
            profile += np.convolve(np.pad(band/band.mean(), 3, mode='wrap'), KERNEL, 'valid')
    if profile.mean() <= 0:
        return None
    profile /= profile.mean()
    k = int(profile.argmax())
    other = ((profile >= np.roll(profile, 1)) & (profile > np.roll(profile, -1)) &
             (np.abs((np.arange(n)-k+n/2) % n-n/2) >= .2*n))
    return dict(rate=bpm, phase=k/n, height=float(profile[k]),
                ambiguous=bool(np.any(profile[other] >= .9*profile[k])))


def distance(a, b, midpoint):
    # Both absolute phases refer to bin zero of this recording.
    cycles = (a['phase']-b['phase'])-midpoint*(a['rate']-b['rate'])/60
    return abs((cycles+.5) % 1-.5)*30000*(1/a['rate']+1/b['rate'])


def supported(p):
    return p is not None and p['height'] >= 1.2


def stats(rows):
    c = Counter(windows=len(rows))
    for i, row in enumerate(rows):
        if not row['path']:
            c['missing'] += 1
        for key in ('local', 'global'):
            p = row[key]
            if not supported(p):
                continue
            c[key+'_strong'] += 1
            c[key+'_ambiguous'] += int(p['ambiguous'])
            for step in (1, 4):
                if i < step or not supported(rows[i-step][key]):
                    continue
                gap = distance(rows[i-step][key], p, 6+3*(i-step/2))
                label = f'{key}_{step*3}s'
                c[label+'_pairs'] += 1
                c[label+'_within50'] += int(gap <= 50)
        if not row['path']:
            continue
        c['competitor'] += int(row['competing'])
        c['top_near_global'] += int(row['near'][0])
        c['any_near_global'] += int(any(row['near']))
        if i and rows[i-1]['path']:
            c['adjacent'] += 1
            for key in ('top', 'path'):
                c[key+'_change'] += int(abs(row[key]/rows[i-1][key]-1) > .025)
    return c


def diagnose(bins, frames, initial):
    windows = estimate(bins, frames)
    for i, w in enumerate(windows):
        first = (i*3*48000+511)//512
        part = bins[first:first+1125]
        require(len(part) == 1125, 'window length')
        w['global'] = fold(part, first, initial)
        w['local'] = fold(part, first, w['path'])
        if w['path']:
            env = np.column_stack(((10*part[:, 0]+203*part[:, 1])/213, part[:, 0]))
            scores = native_evidence(env)+PRIOR
            values = [scores[int((r-RATES[0])*4)] for r in w['peaks']]
            w.update(top=w['peaks'][0], competing=bool(max(values[1:], default=0) >= .9*values[0]),
                     near=[abs(initial/r-1) <= .025 for r in w['peaks']])
    return windows


def supplied(base, wav):
    prev = base/'s459-20261220/supplied'
    rows = json.loads(bound(prev/'replay.json', REPLAY))
    manifest = bound(prev/'sources.sha256', SOURCES).decode().splitlines()
    for line, row in zip(manifest, rows, strict=True):
        digest, name = line.split('  ', 1)
        path = Path(name)
        bound(path, digest)
        pcm = decode(path)
        require(sha(pcm) == row['pcm'] and len(pcm) == row['frames']*4, 'supplied PCM')
        with wave.open(str(wav), 'wb') as out:
            out.setparams((2, 2, 48000, 0, 'NONE', 'not compressed'))
            out.writeframes(pcm)
        yield 'supplied', row['pcm'], row['raw']


def clips(base, audio, wav, controls):
    yield from supplied(base, wav)
    for (meta, old), frozen in zip(inputs(base), prior(base), strict=True):
        if frozen['pcm'] in controls:
            data = (audio/meta['file']).read_bytes()
            require(identity(data, meta) == frozen['pcm'], 'control PCM')
            wav.write_bytes(data)
            yield 'control', frozen['pcm'], old['raw']


def capture(base, audio, controls):
    verify(base)
    env = base/'s380-20261214/probe/target/release/wav-audit'
    trace = base/'s452-20261220/retry/probe/target/release/wav-audit'
    bound(env, ENV)
    bound(trace, EXE)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp)/'input.wav'
        for group, pcm, raw in clips(base, audio, wav, controls):
            with wave.open(str(wav)) as f:
                frames = f.getnframes()
            a, b = run([env, wav]), run([trace, wav])
            require(a.stdout == b.stdout == raw.encode(), 'S341 parity')
            lines = b.stderr.decode().splitlines()
            route = branch(lines, raw)
            initial = next(int(s.split()[2])/1000 for s in lines if s.startswith('frequency false '))
            bins = np.frombuffer(a.stderr, dtype='<f4').reshape(-1, 2).astype(float)
            windows = diagnose(bins, frames, initial)
            rows.append(dict(group=group, pcm=pcm, route=route, initial=initial, windows=windows,
                             trace=[s for s in lines if s.startswith(('support ', 'choices ', 'frequency '))]))
    require(len(rows) == len({r['pcm'] for r in rows}) == 4, 'coverage')
    return rows


def summary(rows):
    result = {}
    for group in ('supplied', 'control'):
        counts = Counter()
        for row in rows:
            if row['group'] != group:
                continue
            counts.update(stats(row['windows']))
            counts['tracks'] += 1
            for s in row['trace']:
                if s.startswith('support '):
                    at, best = map(float, s.split()[1:])
                    if at < 1.2:
                        counts['floor'] += 1
                        counts['no_nearby_peak'] += int(at == 0)
                    elif at < .60*best:
                        counts['relative'] += 1
        require(counts['tracks'] == 2, 'group')
        result[group] = counts
    return result


if __name__ == '__main__':
    root, audio, digest, output = sys.argv[1:]
    controls = json.loads(bound(Path('controls.json'), digest))
    data = capture(Path(root), Path(audio), controls)
    with Path(output+'.json').open('x') as out:
        json.dump(data, out, sort_keys=True, allow_nan=False)
    with Path(output+'-summary.json').open('x') as out:
        json.dump(summary(data), out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
