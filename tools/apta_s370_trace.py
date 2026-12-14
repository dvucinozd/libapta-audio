# SPDX-License-Identifier: Apache-2.0
"""Instrument a private host copy of S341 and require exact output parity."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery


def build(base, work):
    harness = base / 's350-20261213'
    work.mkdir()
    for name, digest in [
        ('src/main.rs', '9a87c2aceb832933594632e92f806d21a7c4357ba11cfb09327ebf443175790a'),
        ('Cargo.toml', 'c2c137a657402f7a4610b746f1f4aef78f8edf47f1a512c039bef8248a0ec03a'),
        ('Cargo.lock', '5eb13c702e6465915962892f936cbe0a87b0b4df7f54c9b7499c6f866f279bfe'),
    ]:
        data = (harness / name).read_bytes()
        require(sha(data) == digest, 'changed harness')
        (work / name).parent.mkdir(exist_ok=True)
        (work / name).write_bytes(data)
    rust = Path(__file__).resolve().parents[1] / 'rust'
    shutil.copytree(rust / 'src', work / 'local/src')
    shutil.copyfile(rust / 'Cargo.toml', work / 'local/Cargo.toml')
    path = work / 'local/src/spectral_grid.rs'
    code = path.read_text()
    require(sha(code.encode()) == 'a83749b80ada2271847f15b622ae5c91b30a55fe3023ea412d25bb20109a8fd0',
            'changed grid source')
    for needle, log in [
        ('first = Some(point);', 'std::eprintln!("peak {point} {cells}");'),
        ('if at < 1.2 || at < 0.60 * best {', 'std::eprintln!("support {at} {best}");'),
        ('if product > 0.0 {', 'std::eprintln!("product {product}");'),
        ('let anchor = phase as f64 / cells as f64 * period_frames;',
         'std::eprintln!("winner {phase} {cells} {period_frames}");'),
    ]:
        require(code.count(needle) == 1, 'instrumentation point')
        code = code.replace(needle, log + '\n' + needle)
    path.write_text(code.replace('use crate::{', 'extern crate std;\nuse crate::{', 1))
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work / 'target/release/wav-audit'


def parse(lines):
    peaks = []
    for line in lines.splitlines():
        key, *args = line.split()
        if key == 'peak':
            peaks.append(dict(point=int(args[0]), cells=int(args[1]), support=[]))
        elif key == 'support':
            peaks[-1]['support'].append(list(map(float, args)))
        elif key == 'product':
            peaks[-1]['product'] = float(args[0])
        else:
            require(key == 'winner', 'trace')
            phase, cells, frames = int(args[0]), int(args[1]), float(args[2])
            require(1 <= len(peaks) <= 2 and all(p['cells'] == cells for p in peaks),
                    'unexpected phase search')
            require(any(p['point'] == phase and p['product'] > 0 for p in peaks), 'winner')
            for p in peaks:
                distance = abs(p['point']-phase)/cells
                p['midpoint'] = abs(distance-.5)*frames/48 <= 70
            return dict(phase=phase, peaks=peaks)
    raise ValueError('missing winner')


def run(base, work):
    verify(base)
    binary = build(base, work)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'input.wav'
        for i, item, row in songs(base):
            if not delivery(row['raw']).beats:
                continue
            decode(item, row, wav)
            proc = subprocess.run([binary, wav], check=True, capture_output=True,
                                  text=True, timeout=90)
            require(proc.stdout == row['raw'], 'changed delivery')
            rows.append(dict(index=i, **parse(proc.stderr)))
            print(len(rows), flush=True)
    require(len(rows) == 52, 'coverage')
    with (work / 'trace.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    run(args.base, args.work)
