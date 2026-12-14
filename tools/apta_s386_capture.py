# SPDX-License-Identifier: Apache-2.0
"""Host-only transfer using the audio member of each pinned timing package."""
import argparse
import io
import json
from pathlib import Path
import tempfile
import wave
from zipfile import ZipFile

from apta_s341 import require, sha, verify
from apta_s382_capture import detect, run
from apta_s383_render import inventory


def bound(path, digest):
    data = path.read_bytes()
    require(sha(data) == digest, 'binding mismatch')
    return data


def packages(folder):
    return pinned_packages(folder, 44,
                           'e48541130579e714154952b0f83dcd1b8b5120ace4b095d2ea212328590066e7')


def pinned_packages(folder, count, binding):
    pins = bound(folder/'bindings', binding)
    hashes = pins.decode().splitlines()
    require(len(hashes) == len(set(hashes)) == count, 'inventory')
    for i, digest in enumerate(hashes):
        with ZipFile(io.BytesIO(bound(folder/f'{i}.osz', digest))) as z:
            names = sorted(z.namelist(), key=lambda n: Path(n).suffix.lower())
            require([Path(n).suffix.lower() for n in names] == ['.mp3', '.osu'], 'members')
            yield digest, z, names


def capture(base, folder, tmp):
    return capture_audio(base, packages(folder), tmp)


def capture_audio(base, sources, tmp, *, exclude=(), diagnostic=None):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    candidate = base/'s381-20261214/candidate'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    bound(candidate, '35bb39c7fcb126d643ae36e5639fc5f48e6bc3cdcfb7c5fa9f7aee670d7a1b8f')
    old = base/'s385-20261214'
    seen = set(bound(old/'seen',
                     'bdf16fbcbe8ec2364d166772b4c55be481f44a7448438ecb1e8a4144c7a9d893')
               .decode().splitlines())
    for path, digest in [
        (old/'capture.json', '4c1389878c82e9f06ea8e9edd0390c571549d8c41dbe17c76245cfae4b4b7f02'),
        (base/'s381-20261214/capture.json',
         'ece28926274fa5ea61557e5d5adf9398206c09fbede5991fc9658e9fac998fb7')]:
        seen.update(r['pcm'] for r in json.loads(bound(path, digest)))
    seen.update(r['pcm'] for r in inventory(base/'s382-20261214'))
    seen.update(exclude)
    rows = []
    src, wav = tmp/'input.mp3', tmp/'input.wav'
    for digest, z, names in sources:
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and n > 0, 'geometry')
            pcm = f.readframes(n)
            require(len(pcm) == n*4, 'short read')
            key = sha(pcm)
            extra = (diagnostic(pcm) if diagnostic and 60*48000 <= n <= 600*48000 else {})
            del pcm
        require(key not in seen, 'PCM overlap')
        seen.add(key)
        result = (detect(base, probe, candidate, wav, n) if 60*48000 <= n <= 600*48000
                  else dict(reason='duration'))
        rows.append(dict(n=n, pcm=key, source=digest, **result, **extra))
        print(len(rows), flush=True)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'folder', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.base, args.folder, Path(work))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
