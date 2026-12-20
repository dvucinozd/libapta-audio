# SPDX-License-Identifier: Apache-2.0
"""Score frozen S450B drum timing against a metronome proxy, not acoustic music."""
from collections import Counter, defaultdict
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import mido

from apta_rekordbox_grid import Reference, score
from apta_s341 import require
from apta_s341_audit import delivery
from apta_s369_score import clock, sync, timeline
from apta_s386_capture import bound
from apta_s432_beats import check
from apta_s450_drums import inventory, MIDI
from apta_s450_score import grade


def reference(midi, meta, row):
    tempi, signatures, attacks = timeline(midi)
    m = int(meta['time_signature'][0])
    if len(tempi) != 1 or tempi[0][0] != 0 or signatures != [(0, (m, 4))]:
        return None, 'clock'
    us = tempi[0][1]
    if abs(60e6/us-int(meta['bpm'])) > .01*int(meta['bpm']):
        return None, 'tempo'
    lag, peak = sync(row['onset'], clock(tempi, attacks))
    if lag is None or abs(lag) > 70 or peak < .10:
        return None, 'alignment'
    duration = row['n']/48
    beats = tuple(round(i*us/1000) for i in range(1+int(duration*1000/us))
                  if round(i*us/1000) < duration)
    return Reference(duration, 6e9/us, beats, beats[::m], m, True), 'aligned'


def report(z, rows):
    counts, aligned = defaultdict(Counter), defaultdict(Counter)
    drummers = defaultdict(set)
    for i, (row, meta) in enumerate(zip(rows, inventory(z), strict=True)):
        require(row['name'] == str(i), 'order')
        m = int(meta['time_signature'][0])
        drummers[m].add(meta['drummer'])
        pair = check(row['raw'], row['published'])
        d = delivery(row['raw'])
        midi = mido.MidiFile(file=io.BytesIO(z.read('groove/'+meta['midi_filename'])))
        ref, status = reference(midi, meta, row)
        counts[m].update(recordings=1, bpm=pair['bpm'], grids=pair['grids'], beats=pair['beats'],
                         raw_meter=int(bool(d.meter)),
                         published_meter=int(bool(delivery(row['published']).meter)))
        counts[m][status] += 1
        if ref is None:
            continue
        r = score(d, ref)
        metrics = grade(d, m, ref.bars, ref.duration_ms)
        aligned[m].update(metrics)
        aligned[m].update(bpm_match=int(r['tempo_ok']), grid_pass=int(bool(r['grid_ok'])),
                          grid_meter=int(bool(r['grid_ok'] and d.meter)),
                          grid_meter_match=int(bool(r['grid_ok'] and metrics['correct'])),
                          joint=int(bool(r['grid_ok'] and metrics['both'])))
    return dict(inventory=counts, aligned_only=aligned,
                drummers={k: len(v) for k, v in drummers.items()})


if __name__ == '__main__':
    rows = json.loads(bound(Path('drums.json'), sys.argv[1]))
    with ZipFile(io.BytesIO(bound(Path('midi.zip'), MIDI))) as z:
        result = report(z, rows)
    with Path(sys.argv[2]).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
