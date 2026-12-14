# SPDX-License-Identifier: Apache-2.0
"""Offline S341 meter-withholding experiment. No reference inputs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile
import wave

import numpy as np

from apta_s341 import decode, read, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_phase_overlap import Delivery


def eligible(d, frames):
    return d.meter == 4 and bool(d.beats) and 60*48000 <= frames <= 600*48000


def changes(pcm, beats):
    x = np.frombuffer(pcm, '<i2').reshape(-1, 2).mean(axis=1)
    freq = np.fft.rfftfreq(65536, 1/48000)
    mask = (freq >= 35) & (freq <= 180)
    prev = None
    for (a, phase, _), (b, next_phase, _) in zip(beats, beats[1:]):
        require(0 <= a < b and b*48 <= len(x) and 0 <= phase < 4 and
                next_phase == (phase+1) % 4, 'invalid grid')
        lo = round((a + .15*(b-a))*48)
        hi = round((a + .85*(b-a))*48)
        require(0 < hi-lo <= 65536, 'invalid window')
        v = np.sqrt(np.abs(np.fft.rfft(x[lo:hi]*np.hanning(hi-lo), 65536))[mask])
        if prev is not None:
            denom = np.linalg.norm(v) + np.linalg.norm(prev)
            delta = np.linalg.norm(v-prev)/denom if denom else 0.
            yield a*48*4//len(x), phase, float(delta)
        prev = v


def decide(values):
    groups = [[[] for _ in range(4)] for _ in range(4)]
    for q, p, x in values:
        require(0 <= q < 4 and 0 <= p < 4 and np.isfinite(x), 'bad feature')
        groups[q][p].append(x)
    votes = []
    for group in groups:
        winner = None
        if min(map(len, group)) >= 6:
            means = [sum(v)/len(v) for v in group]
            peak = max(means)
            if means.count(peak) == 1 and peak >= .05 and peak >= 1.2*means[0]:
                winner = means.index(peak)
        votes.append(winner)
    counts = Counter(votes)
    return any(counts[p] >= 3 for p in (1, 2, 3)), votes


def candidate(d, frames, get_pcm):
    if not eligible(d, frames):
        return d, []
    pcm = get_pcm()
    require(len(pcm) == frames*4, 'PCM length')
    hide, votes = decide(changes(pcm, d.beats))
    if not hide:
        return d, votes
    return Delivery(d.bpm_x100, 0, tuple((t, 65535, b) for t, _, b in d.beats)), votes


def dj_pcm(outputs, item):
    wav = outputs / 'apta-1.1-acceptance-review/audio' / item['file']
    require(sha(wav.read_bytes()) == item['sha256'], 'DJ hash')
    with wave.open(str(wav)) as f:
        n = item['source_total_frames']
        require(f.getparams()[:4] == (2, 2, 48000, n), 'DJ geometry')
        return f.readframes(n)


def inputs(base):
    for i, item, row in songs(base):
        yield 'full', i, row['n'], row['raw'], item, row
    tracks = read(base/'recorded-20261022/spent-development.private.json')['tracks']
    dj = read(base/'s360-20261213/dj.json')
    tracks = [r for r in tracks if 2880000 <= r['source_total_frames'] <= 28800000]
    for item, row in zip(tracks, dj, strict=True):
        require(item['track'] == row['key'], 'DJ identity')
        yield 'dj', item['track'], item['source_total_frames'], row['raw'], item, row
    for group in ('new', 'last', 'prior', 'old'):
        for i, row in enumerate(read(base/f's350-20261213/{group}.json')):
            yield 'short', f'{group}-{i}', row['frames'], row['raw'], None, row


def construct(base, outputs, tmp):
    verify(base)
    results = []
    for kind, key, frames, raw, item, row in inputs(base):
        def load():
            if kind == 'dj':
                return dj_pcm(outputs, item)
            require(kind == 'full', 'unexpected short input')
            return decode(item, row, tmp/'input.wav')
        d = delivery(raw)
        out, votes = candidate(d, frames, load)
        results.append(dict(group=kind, key=key, votes=votes, bpm=out.bpm_x100,
                            meter=out.meter, beats=out.beats))
    require(Counter(r['group'] for r in results) == dict(full=119, dj=59, short=740),
            'coverage')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'outputs', 'dest'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = construct(args.base, args.outputs, Path(work))
    with args.dest.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.dest.read_bytes()))
