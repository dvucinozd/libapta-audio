# SPDX-License-Identifier: Apache-2.0
"""Private, label-free transfer of frozen S372 on complete recordings."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import wave
from zipfile import ZipFile

import apta_s372_track as tracker
from apta_s341 import require, sha, verify
from apta_s341_audit import delivery, flux
from apta_s369_transfer import DIGEST, mixtures, prior

CONTROLS = {
    'music': 'da4bef1cb9b3cdf549e55dc22ae756514781ccc32b440750179b93ae30239d2c',
    'baby': '864e974044cfd8d815e22ecc779e24f2e41944994bdade4b243a5a76e7d7efd7',
}


def archive(path, digest):
    with path.open('rb') as f:
        require(hashlib.file_digest(f, 'md5').hexdigest() == digest, 'archive changed')
    return ZipFile(path)


def control_rows(base, name):
    payload = (base / 's369-20261214' / (name+'.json')).read_bytes()
    require(sha(payload) == CONTROLS[name], 'S369 capture changed')
    return json.loads(payload)


def candidate(base, z, path, work, seen, original):
    src = work / ('mix'+Path(path).suffix)
    src.write_bytes(z.read(path))
    wav = work / 'input.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1',
                    '-i', str(src), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le',
                    str(wav)], timeout=90, check=True)
    with wave.open(str(wav)) as f:
        require(f.getparams()[:3] == (2, 2, 48000), 'geometry')
        n = f.getnframes()
        pcm = f.readframes(n)
    key = sha(pcm)
    require(len(pcm) == n*4 and key not in seen, 'short or repeated PCM')
    seen.add(key)
    row = dict(n=n, pcm=key)
    if not 60*48000 <= n <= 600*48000:
        require(original is None, 'control duration')
        return row
    raw = subprocess.run([base/'s356-20261213/control', wav], check=True,
                         capture_output=True, text=True, timeout=90).stdout
    if original is not None:
        require(key == original['pcm'] and raw == original['raw'], 'control mismatch')
    d = delivery(raw)
    env = flux(pcm)[:, 0] if d.beats else None
    out, info = tracker.track(d, env, n/48)
    return dict(row, raw=raw, beats=out.beats, info=info)


def capture(base, outputs, work):
    verify(base)
    require(sha(Path(tracker.__file__).read_text().encode()) ==
            'd9837b9132561f7956e767f26c9e778a9775ae42e7467998aa22754c47a3aed5',
            'changed tracker')
    seen = prior(base, outputs)
    for name in (*CONTROLS, 'live'):
        if name == 'live':
            source = archive(Path('audio.zip'), 'ccd7f437024807b1a52c0818aa0b7f06')
            old = [None]*35
        else:
            source = archive(base/'s369-20261214'/(name+'.zip'), DIGEST[name])
            old = control_rows(base, name)
        with source as z:
            paths = (sorted(p for p in z.namelist() if p.lower().endswith('.flac')
                            and not p.startswith('__MACOSX/')) if name == 'live'
                     else mixtures(z, name))
            require(len(paths) == len(old), 'inventory')
            rows = []
            for path, ref in zip(paths, old, strict=True):
                row = candidate(base, z, path, work, seen, ref)
                rows.append(dict(row, path=path))
                print(name, len(rows), flush=True)
            dest = Path(name+'-frozen.json')
            with dest.open('x') as out:
                json.dump(rows, out, allow_nan=False)
            print(sha(dest.read_bytes()), dest, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('outputs', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        capture(args.base, args.outputs, Path(work))
