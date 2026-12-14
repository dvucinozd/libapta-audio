# SPDX-License-Identifier: Apache-2.0
"""Paired PCM attenuation with fixed timing and archived proposal replay."""
import json
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s380_capture import estimate
from apta_s382_capture import run
from apta_s386_capture import bound, packages
from apta_s390_capture import packages as pairs, transfer
from apta_s398_capture import pack
from apta_s401_local import flagged, inspect
from apta_s402_capture import decision, quiet

HZ = 48000


def attenuate(pcm, start):
    x = np.frombuffer(pcm, '<i2').reshape(-1, 2).copy()
    require(start >= 8 and len(x) >= (start+12)*HZ, 'missing flank')
    gain = 10**(-24/20)
    ramp = np.linspace(1, gain, HZ//200, endpoint=False)
    section = x[start*HZ-len(ramp):(start+4)*HZ+len(ramp)]
    curve = np.r_[ramp, np.full(4*HZ, gain), ramp[::-1]]
    section[:] = np.rint(section*curve[:, None])
    return x.tobytes()


def original(base):
    return json.loads(bound(base/'s403-20261214/capture.json',
                      'f4106f88ba724b010a71b6fbaea20d070e36cda6da4881b9e76866b3e8622f27'))


def audio(base, work, groups, *, states=('proposal',)):
    from apta_s402_capture import sources
    src, wav = work/'src.mp3', work/'src.wav'
    for i, group in enumerate(groups):
        if i == 1:
            for p, (_, item, row) in zip(group, songs(base), strict=True):
                if decision(p)[0] in states:
                    yield p, decode(item, row, wav)
            continue
        folder = ('s386', '', 's402', 's387', 's390')[i]
        reader = (packages, None, sources, pairs, transfer)[i]
        for p, (_, z, names) in zip(group, reader(base/(folder+'-20261214')), strict=True):
            if decision(p)[0] not in states:
                continue
            src.write_bytes(z.read(names[0]))
            run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
                 '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
                 '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
            with wave.open(str(wav)) as f:
                require(f.getparams()[:3] == (2, 2, HZ), 'format')
                yield p, f.readframes(f.getnframes())


def analyze(base, probe, wav, pcm, start, p, baseline):
    n = len(pcm)//4
    with wave.open(str(wav), 'wb') as f:
        f.setparams((2, 2, HZ, n, 'NONE', 'not compressed'))
        f.writeframes(pcm)
    raw = run([base/'s356-20261213/control', wav]).stdout
    proc = run([probe, wav])
    require(raw == proc.stdout, 'probe mismatch')
    bins = np.frombuffer(proc.stderr, '<f4').reshape(-1, 2).astype(float)
    current = pack(sha(pcm), n, raw.decode(), estimate(bins, n))
    state, rate = decision(current)
    fixed = decision(p)[1]
    local = inspect(bins, n, fixed, 12)
    if baseline:
        require(all(p[k] == v for k, v in current.items()) and
                p['peaks'] == local['peaks'], 'archive mismatch')
    x = np.frombuffer(pcm, '<i2', count=n//HZ*2*HZ).reshape(-1, 2*HZ)
    dips = quiet([float(np.mean(np.square(s, dtype=float))) for s in x])
    return dict(pcm=current['pcm'], state=state, rate=rate, quiet=start in dips,
                fixed=local['flagged'], routed=flagged(local['peaks'], rate)
                if state == 'proposal' else None)


def capture(base, work):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    results = []
    for p, pcm in audio(base, work, original(base)):
        require(sha(pcm) == p['pcm'], 'source')
        start = len(pcm)//(8*HZ)-2
        # The control includes the input file stem in its byte-exact output.
        args = base, probe, work/'input.wav'
        before = analyze(*args, pcm, start, p, True)
        after = analyze(*args, attenuate(pcm, start), start, p, False)
        results.append([before, after])
        print(len(results), flush=True)
    require(len(results) == 19, 'coverage')
    return results


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
