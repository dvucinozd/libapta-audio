# SPDX-License-Identifier: Apache-2.0
"""Capture Rust local power diagnostics without model votes or chart labels."""
import json
import math
import os
from pathlib import Path
import sys
import tempfile

from apta_s341 import decode, require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s405_trace import build
from apta_s408_capture import packages
from apta_s409_capture import previous
from apta_s412_models import archived, addition
from apta_s416_capture import item, inputs as paired
from apta_s417_capture import inputs


def transform(src):
    marker = 'self.stage = Stage::Lag(MIN_LAG);'
    require(src.count(marker) == 1, 'stage')
    return (src.replace(marker, 'audit_windows(bins, check)?;\n        '+marker)
            + '\n' + Path(__file__).with_name('apta_s418_probe.rs').read_text())


def groups(base):
    for name, digest, reader, keys in [
            ('s417', '0c17e8f10fb7fa49c7b050be4d5c24ad67efb00ec2926837de13b6f6407a5d6a',
             inputs, ['primary']),
            ('s416', '3d3c7f3307b1d2199b3ccabc821c626f6fde20cd092b11fa9ecc5f94551402d8',
             paired, ['primary', 'challenge'])]:
        data = json.loads(bound(base/(name+'-20261215')/'replay.json', digest))
        for r, (p, o, z, names) in zip(data, reader(base), strict=True):
            require(r['pcm'] == o['pcm'] and r['n'] == o['n'], 'replay')
            rates = {name+'_'+k: r[k] for k in keys if r[k]}
            if rates:
                yield p['raw'], o, z, names, rates
    for o, r, (digest, z, names) in zip(previous(base), archived(base)[94:],
                                        packages(base), strict=True):
        require(o['source'] == digest, 'package')
        if addition(o, r):
            yield o['raw'], o, z, names, {'s415': delivery(r['raw']).bpm_x100}


def parse(lines, frames, value):
    count = max(1, frames//576000)
    def edge(i):
        return -(-frames*i//(count*512))
    rows = []
    for i in range(count):
        size = edge(i+1)-edge(i)
        powers = []
        vote = value <= 15000
        for line in lines[3*i:3*i+2]:
            tag, *nums = line.split()
            a, b, e = map(float, nums)
            require(tag == 'power' and all(math.isfinite(x) for x in (a, b, e)), 'power')
            vote &= e > 0 and b > a and 2*b >= .02*size*e
            powers.append([a, b, e])
        require(lines[3*i+2] == f'window {size} {str(vote).lower()}', 'window replay')
        rows.append(dict(power=powers, vote=vote))
    flag = 2*sum(w['vote'] for w in rows) > count
    require(lines[3*count] == 'double '+str(flag).lower(), 'majority')
    return dict(value=value, windows=rows, flag=flag)


def measure(binary, wav, frames, value, raw):
    env = dict(os.environ, S418_FRAMES=str(frames), S418_RATE=str(value))
    result = run([binary, wav], env=env)
    require(result.stdout.decode() == raw, 'native stdout')
    return parse(result.stderr.decode().splitlines(), frames, value)


def capture(base, root, work, binary):
    verify(base)
    wav = work/'input.wav'
    data = {}
    for raw, old, z, names, rates in groups(base):
        decode(*item(root/'input.mp3', old, z.read(names[0])), wav)
        require(old['pcm'] not in data, 'duplicate')
        data[old['pcm']] = {k: measure(binary, wav, old['n'], v, raw) for k, v in rates.items()}
        print(len(data), flush=True)
    require(len(data) == 77, 'coverage')
    return data


if __name__ == '__main__':
    base, mount = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    require(mount.parts[:2] == ('/', 'mnt'), 'drive')
    binary = build(base, Path('probe'), transform=transform)
    with tempfile.TemporaryDirectory(dir=mount) as tmp, tempfile.TemporaryDirectory() as work:
        data = capture(base, Path(tmp), Path(work), binary)
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
