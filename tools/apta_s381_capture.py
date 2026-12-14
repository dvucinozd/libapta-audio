# SPDX-License-Identifier: Apache-2.0
"""Run the isolated Rust decision on numeric S380 features only."""
import argparse
import json
from pathlib import Path
from statistics import median
import subprocess

from apta_s341 import require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s374_tempo import HASHES, inventory


def encode(frames, windows):
    fields = [frames]
    for w in windows:
        require(len(w['peaks']) <= 3, 'peak count')
        values = [w['path'], *w['peaks']]
        fields.extend(round(100*v) if v is not None else 0 for v in values)
        fields.extend([0]*(4-len(values)))
    return ' '.join(map(str, fields))


def capture(base, binary):
    verify(base)
    data = (base/'s380-20261214/capture.json').read_bytes()
    require(sha(data) == '463f06d3b8df2392fcfd886ef85818e82218c09cf4d5e994593fc8f74b7f45d3',
            'S380 changed')
    groups = json.loads(data)
    lines, pending, rows = [], [], []
    for name in (*HASHES, 'full'):
        inputs = ([r for _, _, r in songs(base)] if name == 'full' else
                  [r for r in inventory(base, name) if 60*48000 <= r['n'] <= 600*48000])
        caps = {c['pcm']: c['native'] for c in groups[name]}
        for r in inputs:
            row = dict(name=name, pcm=r['pcm'])
            rows.append(row)
            if delivery(r['raw']).bpm_x100:
                row.update(reason='bypass', raw=r['raw'])
                continue
            windows = caps[r['pcm']]
            rates = [w['path'] for w in windows if w['path']]
            row['median'] = round(median(rates)*100) if rates else 0
            lines.append(encode(r['n'], windows))
            pending.append(row)
    require(len(rows) == 191 and len(lines) == 99, 'coverage')
    result = subprocess.run([binary.resolve()], input='\n'.join(lines)+'\n', text=True,
                            capture_output=True, check=True, timeout=90)
    for row, line in zip(pending, result.stdout.splitlines(), strict=True):
        reason, value = line.split()
        bpm = int(value)
        require((4000 <= bpm <= 30000) if reason == 'accepted' else bpm == 0, 'bad rate')
        row.update(reason=reason, bpm=bpm)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = capture(args.base, args.binary)
    with args.output.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
