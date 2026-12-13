# SPDX-License-Identifier: Apache-2.0
"""Diagnostic only. Map S356 grid predictions to the untrimmed packet origin."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import subprocess

from apta_rekordbox_grid import read_reference, score
from apta_s341 import local, require, sha, songs, verify
from apta_s341_audit import delivery


def skip(path):
    probe = subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'a:0', '-read_intervals',
        '%+#1', '-show_entries', 'stream=sample_rate:packet_side_data=skip_samples',
        '-of', 'json', str(path)], timeout=90)
    meta = json.loads(probe)
    packet, = meta['packets']
    stream, = meta['streams']
    samples = sum(int(s.get('skip_samples', 0)) for s in packet.get('side_data_list', []))
    return samples, int(stream['sample_rate'])


def transfer(base):
    verify(base)
    changes = Counter()
    for i, item, row in songs(base):
        d = delivery(row['raw'])
        if not d.beats:
            continue
        p = local(item['path'])
        require(p.suffix.lower() == '.mp3' and sha(p.read_bytes()) == row['source'], 'source')
        samples, rate = skip(p)
        ms = round(1000*samples/rate)
        data = (base / f's356-20261213/refs/{i}.dat').read_bytes()
        require(sha(data) == row['dat'], 'reference')
        ref = read_reference(data, row['n'], 48000)
        moved = replace(d, beats=tuple((t+ms, phase, b) for t, phase, b in d.beats))
        a, b = score(d, ref), score(moved, ref)
        print(i, samples, rate, ms, a['grid_ok'], b['grid_ok'], a['joint'], b['joint'])
        changes[a['grid_ok'], b['grid_ok']] += 1
    require(sum(changes.values()) == 52, 'coverage')
    print(changes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    transfer(parser.parse_args().base)
