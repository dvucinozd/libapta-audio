# SPDX-License-Identifier: Apache-2.0
"""Summarize S341 caches and diagnose disagreement without relabelling."""
import argparse
import csv
from pathlib import Path
from statistics import median

from apta_rekordbox_grid import read_reference, score, Delivery
from apta_s341 import read, require, sha, songs, verify
from apta_s341_audit import delivery


def summary(base, labels):
    require(sha(labels.read_bytes()) ==
            'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8',
            'changed DJ labels')
    with labels.open() as f:
        truth = {r['track']: r for r in csv.DictReader(f)}
    dj = read(base / 's360-20261213/dj.json')
    bpm = grids = meter = aligned = first = 0
    for row in dj:
        d = delivery(row['raw'])
        ref = truth[row['key']]
        period = float(ref['beat_period_frames'])
        if d.bpm_x100:
            require(abs(d.bpm_x100 * period / 288000000 - 1) <= .01, 'DJ tempo')
            bpm += 1
        grids += bool(d.beats)
        if d.meter:
            meter += 1
            near = [p for t, p, _ in d.beats
                    if abs(t*48 - int(ref['downbeat_frame'])) <= period*.1]
            aligned += bool(near)
            first += 0 in near
    print('DJ tracks, correct BPM, emitted grids, meters, anchor beat, anchor bar',
          len(dj), bpm, grids, meter, aligned, first)
    clips = [r for g in ('new', 'last', 'prior', 'old')
             for r in read(base / f's350-20261213/{g}-raw/scored.json')]
    print('short tracks, passing grids, missing', len(clips),
          sum(bool(r['good']) for r in clips), sum(not r['bpm'] for r in clips))
    bench = [r['raw_score'] for r in read(base / 's352-20261213/scored.json')
             if not r['sec']]
    print('music WAVs, correct BPM, passing grids', len(bench),
          sum(r['correct'] for r in bench), sum(r['passed'] for r in bench))


def translation(d, ref):
    # Oracle diagnostic only. Use all reference timestamps, not rounded BPM.
    times = [t for t, _, _ in d.beats]
    series = []
    for i, t in enumerate(times):
        j = round((t-ref.beats[0]) * ref.bpm_x100 / 6000000)
        if 0 <= j < len(ref.beats):
            series.append(j-i)
    offset = round(median(series))
    errors = [t-ref.beats[i+offset] for i, t in enumerate(times)
              if 0 <= i+offset < len(ref.beats)]
    shift = round(median(errors))
    moved = Delivery(d.bpm_x100, d.meter, tuple((t-shift, p, b) for t, p, b in d.beats))
    return shift, errors[-1]-errors[0], score(moved, ref)['grid_ok']


def cases(base, rows):
    print('full published, tempo OK, grid, grid OK, meter, joint',
          *(sum(bool(r[k]) for r in rows) for k in
            ('bpm', 'tempo_ok', 'grid', 'grid_ok', 'meter', 'joint')))
    print('max deviation from rounded PQTZ tempo', max(r['spacing_ms'] for r in rows))
    for (i, _, source), r in zip(songs(base), rows, strict=True):
        require(r['index'] == i, 'case order')
        if not r['grid']:
            continue
        if not r['grid_ok']:
            data = (base / f's356-20261213/refs/{i}.dat').read_bytes()
            require(sha(data) == source['dat'], 'cached DAT')
            ref = read_reference(data, source['n'], 48000)
            print('grid', i, round(r['beat_f1'], 3), r['period'],
                  translation(delivery(source['raw']), ref), r['pulse_ratio'])
        elif r['meter']:
            print('bar', i, r['joint'], r['rotation'], round(r['rotated_f1'], 3),
                  r['loudest'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('labels', type=Path)
    parser.add_argument('private_json', type=Path)
    args = parser.parse_args()
    verify(args.base)
    summary(args.base, args.labels)
    cases(args.base, read(args.private_json))
