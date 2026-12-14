# SPDX-License-Identifier: Apache-2.0
"""Apply frozen S382 detection to complete MusicNet files, without CSVs."""
import argparse
import json
from pathlib import Path
import tempfile
import wave

from apta_s341 import read, require, sha, verify
from apta_s382_capture import detect, run
from apta_s383_render import inventory


def selection(folder):
    data = (folder/'tree').read_bytes()
    require(sha(data) == '265d90e0403af56749b96f30e5faa69aa5076b731ae22dc9c36ed32462e42734',
            'changed tree')
    rows = json.loads(data)
    wavs = [r for r in rows if r['path'].endswith('.wav') and 6100000 <= r['size'] <= 24000000]
    require(len(wavs) == 30, 'inventory')
    return sorted(wavs, key=lambda r: r['lfs']['oid'])


def capture(base, folder, wav):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    candidate = base/'s381-20261214/candidate'
    control = base/'s381-20261214/capture.json'
    for path, digest in [
        (probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887'),
        (candidate, '35bb39c7fcb126d643ae36e5639fc5f48e6bc3cdcfb7c5fa9f7aee670d7a1b8f'),
        (control, 'ece28926274fa5ea61557e5d5adf9398206c09fbede5991fc9658e9fac998fb7'),
        (folder/'seen', 'bdf16fbcbe8ec2364d166772b4c55be481f44a7448438ecb1e8a4144c7a9d893')]:
        require(sha(path.read_bytes()) == digest, 'binding')
    seen = set((folder/'seen').read_text().splitlines())
    seen.update(r['pcm'] for r in read(control))
    seen.update(r['pcm'] for r in inventory(base/'s382-20261214'))
    rows = []
    for item in selection(folder):
        source = folder/Path(item['path']).name
        digest = sha(source.read_bytes())
        require(digest == item['lfs']['oid'], 'audio')
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', source, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and n > 0, 'geometry')
            pcm = f.readframes(n)
            require(len(pcm) == n*4, 'short read')
            key = sha(pcm)
        require(key not in seen, 'PCM overlap')
        seen.add(key)
        result = (detect(base, probe, candidate, wav, n) if 60*48000 <= n <= 600*48000
                  else dict(reason='duration'))
        rows.append(dict(n=n, pcm=key, source=digest, **result))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'folder', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.base, args.folder, Path(work)/'input.wav')
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
