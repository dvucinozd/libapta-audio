# SPDX-License-Identifier: Apache-2.0
"""Score frozen decisions against explicit MIDI quarter-note clocks."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
from zipfile import ZipFile

import mido

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s382_capture import members


def clock(song, n):
    if song.type not in (0, 1) or song.ticks_per_beat <= 0:
        return None
    tick = 0
    tempos = set()
    for msg in song.merged_track:
        tick += msg.time
        if msg.type == 'set_tempo':
            if not tempos and tick:
                return None
            tempos.add(msg.tempo)
    if len(tempos) != 1 or tick < 16*song.ticks_per_beat:
        return None
    tempo = tempos.pop()
    if tempo <= 0 or abs(n/48000-tick/song.ticks_per_beat*tempo/1e6) > 5:
        return None
    return tempo


def grade(bpm, tempo):
    if not bpm:
        return 'absent'
    if tempo is None:
        return 'unknown'
    for label, target in [('correct', 6000000000), ('half', 3000000000), ('double', 12000000000)]:
        if abs(bpm*tempo-target)*100 <= target:
            return label
    return 'other'


def score(z, data, digest):
    require(sha(data) == digest, 'capture')
    rows = []
    for name, p in zip(members(z), json.loads(data), strict=True):
        src = z.read(name)
        require(sha(src) == p['source'], 'pair')
        r = dict(reason=p['reason'])
        rows.append(r)
        if p['reason'] in ('duplicate', 'duration'):
            continue
        tempo = clock(mido.MidiFile(file=io.BytesIO(src)), p['n'])
        before = delivery(p['raw']).bpm_x100 if p['reason'] == 'bypass' else 0
        require(bool(before) == (p['reason'] == 'bypass'), 'control')
        require(bool(p.get('bpm')) == (p['reason'] == 'accepted'), 'proposal')
        r.update(supported=tempo is not None, before=grade(before, tempo),
                 median=grade(before or p['median'], tempo), after=grade(before or p['bpm'], tempo))
    return rows


def gate(rows):
    new = [r for r in rows if r['reason'] == 'accepted']
    return bool(new) and all(r['after'] == 'correct' for r in new) and all(
        r['before'] == r['after'] for r in rows if r['reason'] == 'bypass')


def report(rows):
    print(Counter(r['reason'] for r in rows))
    for group in ('bypass', 'missing', 'accepted'):
        part = [r for r in rows if 'supported' in r and
                (r['before'] == 'absent' if group == 'missing' else r['reason'] == group)]
        print(group, Counter(r['supported'] for r in part))
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in part))
    print('transfer pass', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with ZipFile(args.archive) as source:
        rows = score(source, args.capture.read_bytes(), args.digest)
    with args.output.open('x') as out:
        json.dump(rows, out)
    report(rows)
