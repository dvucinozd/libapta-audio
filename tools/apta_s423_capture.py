# SPDX-License-Identifier: Apache-2.0
"""Paired frozen binaries on complete, previously exposed DJ WAVs."""
import io
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import read, require, sha, songs, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s422_capture import check


def inputs(base):
    manifest = read(base/'recorded-20261022/spent-development.private.json')['tracks']
    dj = read(base/'s360-20261213/dj.json')
    eligible = [r for r in manifest if 2880000 <= r['source_total_frames'] <= 28800000]
    require(len(manifest) == 60 and len(eligible) == 59, 'inventory')
    for r, old in zip(eligible, dj, strict=True):
        require(r['track'] == old['key'], 'DJ order')
        yield r, old


def identity(data, meta):
    require(sha(data) == meta['sha256'], 'source')
    with wave.open(io.BytesIO(data)) as f:
        n = meta['source_total_frames']
        require(f.getparams()[:4] == (2, 2, 48000, n), 'full WAV')
        pcm = f.readframes(n)
        require(len(pcm) == n*4, 'short PCM')
        return sha(pcm)


def prepare(base, folder, work):
    prev = json.loads(bound(base/'s422-20261215/capture.json',
                      '8f19bd0d073d6e2cb7eacfddf184ce6ef8349f01edd8a501d18c1a2bf3cd847a'))
    pcm = {p['pcm'] for p in prev}
    sources = {p['source'] for _, _, p in songs(base)}
    require(len(pcm) == 402, 'S422 population')
    rows = []
    for i, (r, old) in enumerate(inputs(base)):
        data = (folder/r['file']).read_bytes()
        key = identity(data, r)
        path = work/str(i)/'input.wav'
        path.parent.mkdir()
        path.write_bytes(data)
        rows.append((key, key in pcm or r['sha256'] in sources, path, old['raw']))
    require(len({r[0] for r in rows}) == 59, 'duplicate DJ PCM')
    return rows


def capture(base, folder, work):
    verify(base)
    binary = base/'s422-20261215/probe/target/release/wav-audit'
    bound(binary, 'c093f9c6f0fb3c7417b187aa1886212300e9610128af2545216c9de07e76a896')
    rows = prepare(base, folder, work)
    print('overlap', sum(r[1] for r in rows), flush=True)
    data = []
    for key, duplicate, wav, raw in rows:
        prior = run([base/'s356-20261213/control', wav])
        require(prior.stdout == raw.encode(), 'S341 replay')
        result = run([binary, wav])
        output = result.stdout.decode()
        lines = result.stderr.decode().splitlines()
        data.append(dict(pcm=key, duplicate=duplicate, raw=output, lines=lines,
                         state=check(raw, output, lines)))
        print(len(data), flush=True)
    require(sum(p['state'] == 'prior' for p in data) == 54, 'prior count')
    return data


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(sys.argv[2]), Path(work))
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print(sha(path.read_bytes()))
