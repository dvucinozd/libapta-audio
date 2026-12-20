# SPDX-License-Identifier: Apache-2.0
"""Grade frozen S452 winners against the S451 and S446 references."""
from collections import Counter, defaultdict
import csv
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import mido

from apta_s341 import read, require, verify
from apta_s386_capture import bound
from apta_s431_capture import GROUPS
from apta_s446_score import references
from apta_s450_drum_score import reference
from apta_s450_drums import MIDI, inventory
from apta_s450_score import regress
from apta_s451_capture import DRUMS

TRACE = '53e464809c01723fc37cbc6bfe58da8c177550c1ff3aef8de9c90549b1f679da'
DJ = 'c19458c1d2fff259cbb5d899e41d57a8fa30c3a63958ea7d7941cb5495756781'
COUNTS = dict(clips_3=50, clips_4=665, drums_3=4, drums_4=11, dj=59, dat=119)


def paired(winners, target):
    require(math.isfinite(target) and target > 0, 'reference')
    require(len(winners) == 2 and all(type(k) is int and (k == 0 or 19 <= k <= 140)
                                      for k in winners), 'winners')
    before, after = [bool(k and abs(target/(5625/k)-1) <= .025) for k in winners]
    change = ('kept' if after else 'loss') if before else ('gain' if after else 'miss')
    return Counter({change: 1}, count=1, changed=int(winners[0] != winners[1]),
                   weighted=int(before), raw=int(after), unavailable=int(0 in winners))


def verdict(groups):
    return 'advance' if groups['clips_3']['gain'] and not any(
        c['loss'] for c in groups.values()) else 'reject'


def targets(base, labels):
    folder = base/'s350-20261213'
    for group, _ in GROUPS:
        for row, g in zip(read(folder/f'{group}.json'), read(folder/f'{group}-raw/scored.json'),
                          strict=True):
            require(row['name'] == g['name'], 'clip identity')
            name = f"clips_{g['tm']}" if g['tm'] in (3, 4) else 'unknown_meter'
            yield group, row['pcm'], name, g['tempo']
    folder = base/'s450-20261220'
    drums = json.loads(bound(folder/'drums.json', DRUMS))
    with ZipFile(io.BytesIO(bound(folder/'midi.zip', MIDI))) as z:
        for row, meta in zip(drums, inventory(z), strict=True):
            midi = mido.MidiFile(file=io.BytesIO(z.read('groove/'+meta['midi_filename'])))
            ref, status = reference(midi, meta, row)
            yield 'drums', row['pcm'], (f'drums_{ref.numerator}' if ref else status), (
                ref.bpm_x100/100 if ref else None)
    with labels.open() as f:
        lookup = {r['track']: r for r in csv.DictReader(f)}
    for group, row, ref, _ in references(base, lookup, json.loads(bound(Path('capture.json'), DJ))):
        require(ref.supported and ref.numerator == 4, 'song reference')
        yield group, row['pcm'], group, ref.bpm_x100/100


def evaluate(base, labels, rows):
    verify(base)
    regress(base, labels)
    traces = json.loads(bound(base/'s451-20261220/retry/trace.json', TRACE))
    require(len(traces) == 756, 'S451 coverage')
    for trace, row in zip(traces, rows[:756], strict=True):
        lag = [int(s.split()[1]) for s in trace['lines'] if s.startswith('lag ')]
        require((lag or [0]) == row['winners'][:1] and trace['pcm'] == row['pcm'],
                'S451 winner')
    groups = defaultdict(Counter)
    excluded = Counter()
    for row, (group, pcm, key, target) in zip(rows, targets(base, labels), strict=True):
        require(row['pcm'] == pcm and row['group'] == group, 'input order')
        if key in COUNTS:
            groups[key].update(paired(row['winners'], target))
        else:
            excluded[key] += 1
    require(excluded == {'unknown_meter': 25, 'alignment': 1} and
            {k: c['count'] for k, c in groups.items()} == COUNTS, 'inventory')
    require([groups[k]['weighted'] for k in ('clips_3', 'clips_4')] == [4, 356], 'S451 windows')
    return dict(groups=groups, excluded=excluded, decision=verdict(groups), total=sum(groups.values(), Counter()))


if __name__ == '__main__':
    data = json.loads(bound(Path('paired.json'), sys.argv[3]))
    report = evaluate(Path(sys.argv[1]), Path(sys.argv[2]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(report, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
