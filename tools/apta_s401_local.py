# SPDX-License-Identifier: Apache-2.0
"""Local peak evidence on a PCM-only S400 subset. No reference reads."""
import json
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s374_tempo import PRIOR, RATES, peaks
from apta_s382_capture import run
from apta_s386_capture import bound, packages
from apta_s400_changes import records

LENGTHS = (4, 6, 12)


def local_peaks(x):
    z = np.clip((x-x.mean(0))/np.maximum(x.std(0), 1e-12), -3, 3)
    z -= z.mean(0)
    lags = np.arange(283)
    ac = np.zeros(len(lags))
    for channel, weight in zip(z.T, (.7, .3), strict=True):
        ac += weight*np.correlate(channel, channel, 'full')[len(x)-1:len(x)+282]
    ac /= len(x)-lags
    e = (40*np.interp(5625/RATES, lags, ac) + 25*np.interp(11250/RATES, lags, ac))/65
    return [] if e.max() < .10 else [round(100*p) for p in peaks(e+PRIOR)]


def contrary(row, rate):
    return bool(row and rate and not any(abs(v-r)*100 <= 3*r
                for v in row for r in (rate/2, rate, rate*2)))


def flagged(rows, rate):
    indices = set()
    length = 0
    for i, row in enumerate(rows):
        length = length+1 if contrary(row, rate) else 0
        if length >= 5:
            indices.update(range(i-4, i+1))
    return sorted(indices)


def inspect(bins, frames, rate, seconds):
    env = np.column_stack(((10*bins[:, 0]+203*bins[:, 1])/213, bins[:, 0]))
    rows = [local_peaks(env[(i+511)//512:(i+seconds*48000+511)//512])
            for i in range(0, frames-seconds*48000+1, 48000)]
    return dict(peaks=rows, flagged=flagged(rows, rate))


def capture(base, work):
    verify(base)
    data, prior = records(base)
    ids = json.loads(bound(Path('cohort.json'),
                     '804d44cabcf971b0bbdd2fb537b99bfa50a6545a1ef1105c3277bce1fa719a6d'))
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    wav, src = work/'input.wav', work/'input.mp3'
    result = {}

    def process(p, vote, frames):
        proc = run([probe, wav])
        require(proc.stdout == p['raw'].encode(), 'S341 bytes')
        bins = np.frombuffer(proc.stderr, '<f4').reshape(-1, 2).astype(float)
        require(bins.shape == (frames//512+1, 2) and np.isfinite(bins).all(), 'geometry')
        rate = vote['bpm'] or p['rates'][0]
        result[p['pcm']] = {str(s): inspect(bins, frames, rate, s) for s in LENGTHS}
        print(len(result), flush=True)

    for (_, z, names), p, vote in zip(packages(base/'s386-20261214'), data[0],
                                       prior[0], strict=True):
        if p['pcm'] not in ids:
            continue
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and
                    sha(f.readframes(n)) == p['pcm'], 'S386 PCM')
        process(p, vote, n)
    for (_, item, r), p, vote in zip(songs(base), data[1], prior[1], strict=True):
        require(r['pcm'] == p['pcm'], 'S356 order')
        if p['pcm'] in ids:
            decode(item, r, wav)
            process(p, vote, r['n'])
    require(len(result) == 14 and sorted(result) == ids, 'cohort')
    return result


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
