# SPDX-License-Identifier: Apache-2.0
"""Trace native stops on S356 without reading tempo references."""
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s407_capture import parse_power
from apta_s409_capture import parts, path_info


def check(row, raw):
    info = path_info(row['lines'], raw)
    candidates = row['candidates']
    require(bool(candidates) == (not delivery(raw).bpm_x100 and bool(info['frequency'])),
            'candidate scope')
    if candidates:
        require(candidates[0]['tempo'] == info['frequency'][0], 'first scan')
    if info['fallback'] and candidates:
        reasons = parts(candidates[0])
        n = info['accepted']
        require(reasons[:n] == ['ok']*n, 'quarter prefix')
        if info['failed'] and info['terminal'] != 'stop quarter_range':
            require(info['terminal'] == 'stop quarter_'+reasons[n], 'quarter stop')
    return info


def capture(base, work):
    verify(base)
    trace, probe = [base/f's{i}-20261214/probe/target/release/wav-audit' for i in (405, 407)]
    bound(trace, '50a80ab131a1ee21b58fff0e50a04fcb4ff60e584b962c06c950ee081212ba50')
    bound(probe, '2e0e58767171e187f618cef9ce8a71adee2557bafb98627e40e9d38a304c2453')
    wav = work/'input.wav'
    data = []
    delivered = 0
    for _, item, old in songs(base):
        decode(item, old, wav)
        result = run([trace, wav])
        require(result.stdout == old['raw'].encode(), 'S341 stdout')
        lines = result.stderr.decode().splitlines()
        row = dict(pcm=old['pcm'], n=old['n'], lines=lines, candidates=[])
        if delivery(old['raw']).bpm_x100:
            delivered += 1
        elif path_info(lines, old['raw'])['frequency']:
            other = run([probe, wav])
            require(other.stdout == result.stdout, 'S407 stdout')
            row['candidates'] = parse_power(other.stderr, dict(row, raw=old['raw']))['candidates']
        check(row, old['raw'])
        data.append(row)
        print(len(data), flush=True)
    require(len(data) == len({p['pcm'] for p in data}) == 119 and delivered == 61, 'coverage')
    return data


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        data = capture(Path(sys.argv[1]), Path(work))
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
