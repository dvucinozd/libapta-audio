# SPDX-License-Identifier: Apache-2.0
"""Replay S411 and assemble two diagnostic sets without chart grades."""
import json
from pathlib import Path, PureWindowsPath
import sys
import tempfile

from apta_s341 import decode, require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s403_capture import paired, packages, transfer
from apta_s411_capture import route
from apta_s412_models import archived


def slow(value):
    return value if 0 < value <= 10000 else 0


def inputs(base):
    data = json.loads(bound(base/'s403-20261214/capture.json',
                      'f4106f88ba724b010a71b6fbaea20d070e36cda6da4881b9e76866b3e8622f27'))
    sources = (packages(base/'s387-20261214'), transfer(base/'s390-20261214'))
    for g, prior, items in zip(data[-2:], paired(base), sources, strict=True):
        for p, o, (digest, z, names) in zip(g, prior, items, strict=True):
            require(o['source'] == digest and p['pcm'] == o['pcm'], 'source')
            yield p, o, z, names


def item(path, old, audio):
    path.write_bytes(audio)
    windows = PureWindowsPath(path.parts[2]+':/', *path.parts[3:])
    return dict(path=str(windows)), dict(n=old['n'], pcm=old['pcm'], source=sha(audio))


def deliveries(base, root, work, records):
    verify(base)
    binary = base/'s411-20261214/probe/target/release/wav-audit'
    bound(binary, 'e6a763a5fe7b3b5522524a7ce3dbd4e0e71044842ad263d72b43fad6852d8ba4')
    wav = work/'input.wav'

    def retry():
        result = run([binary, wav])
        return result.stdout.decode(), result.stderr.decode().splitlines()

    for p, o, z, names in records:
        decode(*item(root/'input.mp3', o, z.read(names[0])), wav)
        raw = run([base/'s356-20261213/control', wav]).stdout.decode()
        require(raw == p['raw'], 'control')
        result = route(raw, retry)
        value = delivery(result['raw']).bpm_x100 if result['path'] != 'prior' else 0
        yield p, dict(pcm=p['pcm'], n=o['n'], primary=slow(value), result=result)


def replay(base, root, work):
    rows = []
    for p, record in deliveries(base, root, work, inputs(base)):
        rows.append(dict(pcm=record['pcm'], n=record['n'], primary=record['primary'],
                         challenge=slow(p['test']['rate']), result=record['result']))
        print(len(rows), flush=True)
    keys = {p['pcm'] for p in rows}
    require(len(keys) == len(rows) == 58 and
            keys.isdisjoint(p['pcm'] for p in archived(base)[94:]), 'overlap')
    require(sum(bool(p['challenge']) for p in rows) == 33, 'challenge')
    return rows


if __name__ == '__main__':
    base, mount = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    require(mount.parts[:2] == ('/', 'mnt'), 'drive')
    with tempfile.TemporaryDirectory(dir=mount) as tmp, tempfile.TemporaryDirectory() as work:
        rows = replay(base, Path(tmp), Path(work))
    path = Path('replay.json')
    with path.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(path.read_bytes()))
