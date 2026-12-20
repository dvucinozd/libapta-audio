# SPDX-License-Identifier: Apache-2.0
"""S450 private host capture on complete SWD audio, without reading annotations."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import wave
from zipfile import ZipFile

import numpy as np

from apta_s341 import read, require, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s432_beats import check
from apta_s448_score import S446

ARCHIVE = '774b9b874a82af042ee76f38260acab16bf6ef275c6d67363f96ce63167b99f5'
PREFIX = '01_RawData/audio_wav/'


def archive():
    path = Path('swd.zip')
    with path.open('rb') as f:
        require(hashlib.file_digest(f, 'sha256').hexdigest() == ARCHIVE, 'SWD archive')
    return ZipFile(path)


def earlier(base):
    history = json.loads(bound(base/'s446-20261219/delivery.json', S446))
    seen = {r['pcm'] for r in history['rows']}
    for group in ('new', 'last', 'prior', 'old'):
        seen.update(r['pcm'] for r in read(base/f's350-20261213/{group}.json'))
    music = bound(base/'s385-20261214/capture.json',
                  '4c1389878c82e9f06ea8e9edd0390c571549d8c41dbe17c76245cfae4b4b7f02')
    seen.update(r['pcm'] for r in json.loads(music))
    return seen, history['binaries']


def distributed(z):
    names = sorted(n for n in z.namelist() if n.startswith(PREFIX) and n.endswith('.wav'))
    require(len(names) == len(set(names)) == 48, 'distributed audio')
    for name in names:
        yield Path(name).stem, z.read(name)


def capture(base, files, tmp, expected, swd=False):
    verify(base)
    seen, digests = earlier(base)
    host = base/'s446-20261219/host'
    for mode, digest in zip(('raw', 'published'), digests, strict=True):
        bound(host/mode, digest)
    src, wav = tmp/'source.wav', tmp/'input.wav'
    rows = []
    for name, data in files:
        src.write_bytes(data)
        with wave.open(str(src)) as f:
            frames, rate = f.getnframes(), f.getframerate()
            if swd:
                require((f.getnchannels(), rate) == (1, 22050), 'source geometry')
        if not 60*rate <= frames <= 600*rate:
            continue
        run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1', '-i', src,
             '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and abs(n-frames*48000/rate) <= 1,
                    'decoded geometry')
            pcm = f.readframes(n)
        digest = sha(pcm)
        require(len(pcm) == n*4 and digest not in seen, 'short or repeated PCM')
        seen.add(digest)
        a, b = [run([host/m, wav]) for m in ('raw', 'published')]
        require(run([base/'s356-20261213/control', wav]).stdout == a.stdout, 'S341 parity')
        raw, published = a.stdout.decode(), b.stdout.decode()
        check(raw, published)
        width, fingerprint = map(int, a.stderr.split())
        require(a.stderr == b.stderr and width == 466, 'wave parity')
        x = np.frombuffer(pcm, '<i2').reshape(-1, 2).mean(axis=1)
        rms = np.sqrt(np.mean(x[:n//480*480].reshape(-1, 480)**2, axis=1))
        onset = np.maximum(0, np.diff(np.log1p(rms), prepend=0))
        rows.append(dict(name=name, pcm=digest, n=n, raw=raw, published=published,
                         wave=fingerprint, onset=onset.tolist()))
        print(len(rows), flush=True)
    require(len(rows) == expected, 'duration coverage')
    return rows


if __name__ == '__main__':
    with archive() as z, tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), distributed(z), Path(work), 46, swd=True)
    with Path('capture.json').open('x') as out:
        json.dump(result, out, allow_nan=False)
