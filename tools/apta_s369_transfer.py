# SPDX-License-Identifier: Apache-2.0
"""S369 whole-mixture development capture. No MIDI or test labels."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import wave
from zipfile import ZipFile

import numpy as np

from apta_s341 import sha, read, require, verify
from apta_s341_audit import delivery
from apta_s368_bars import candidate, eligible
from apta_s368_score import changed

DIGEST = {'music': '87a3fa9f9c940d66c55a4f0fba43d195', 'baby': 'ea1797fc57689a0e33c759c17a2292f5'}


def archive(name):
    path = Path(name+'.zip')
    with path.open('rb') as f:
        require(hashlib.file_digest(f, 'md5').hexdigest() == DIGEST[name], 'archive')
    return ZipFile(path)


def mixtures(z, name):
    return sorted(p for p in z.namelist() if not p.startswith('__MACOSX/')
                  and (p.endswith('/mix.wav') if name == 'baby'
                       else p.endswith('/'+Path(p).parent.name+'.flac')))


def prior(base, outputs):
    seen = {r['pcm'] for r in read(base/'s356-20261213/frozen.json')}
    for group in ('new', 'last', 'prior', 'old'):
        seen.update(r['pcm'] for r in read(base/f's350-20261213/{group}.json'))
    for r in read(base/'recorded-20261022/spent-development.private.json')['tracks']:
        if 2880000 <= r['source_total_frames'] <= 28800000:
            p = outputs/'apta-1.1-acceptance-review/audio'/r['file']
            require(sha(p.read_bytes()) == r['sha256'], 'DJ source')
            with wave.open(str(p)) as f:
                seen.add(sha(f.readframes(f.getnframes())))
    return seen


def run(base, outputs, name, tmp):
    verify(base)
    require(sha(Path(__file__).with_name('apta_s368_bars.py').read_bytes().replace(
        b'\r\n', b'\n')) == '20e5a542f9feb2474473ef38ccf58d37b4f5f59c5953d9db11812910006e728a',
            'changed candidate')
    seen = prior(base, outputs)
    rows = []
    with archive(name) as z:
        paths = mixtures(z, name)
        require(len(paths) == (18 if name == 'music' else 20), 'mixture count')
        for idx, p in enumerate(paths):
            src = tmp/('mix'+Path(p).suffix)
            src.write_bytes(z.read(p))
            wav = tmp/'input.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1',
                            '-i', str(src), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le',
                            str(wav)], timeout=90, check=True)
            with wave.open(str(wav)) as f:
                require(f.getparams()[:3] == (2, 2, 48000), 'geometry')
                n = f.getnframes()
                pcm = f.readframes(n)
            r = dict(n=n, pcm=sha(pcm))
            require(r['pcm'] not in seen, 'duplicate')
            seen.add(r['pcm'])
            rows.append(r)
            if not 60*48000 <= n <= 600*48000:
                continue
            raw = subprocess.run([str(base/'s356-20261213/control'), str(wav)], check=True,
                                 timeout=90, text=True, capture_output=True).stdout
            d = delivery(raw)
            out, votes = candidate(d, n, lambda: pcm)
            hide = changed(d, out, n)
            injected = []
            if eligible(d, n):
                for rotation in range(1, 4):
                    test = replace(d, beats=tuple((t, (phase+rotation)%4, bpm)
                                                   for t, phase, bpm in d.beats))
                    result, _ = candidate(test, n, lambda: pcm)
                    injected.append(changed(test, result, n))
            # Label-independent onset proxy at 10 ms resolution.
            x = np.frombuffer(pcm, '<i2').reshape(-1, 2).mean(axis=1)
            rms = np.sqrt(np.mean(x[:n//480*480].reshape(-1, 480)**2, axis=1))
            onset = np.maximum(0, np.diff(np.log1p(rms), prepend=0))
            r.update(raw=raw, hide=hide, votes=votes, injected=injected,
                     onset=onset.tolist())
            print(idx+1, flush=True)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('outputs', type=Path)
    parser.add_argument('name', choices=DIGEST)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = run(args.base, args.outputs, args.name, Path(work))
    dest = Path(args.name+'.json')
    with dest.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(dest.read_bytes()))
