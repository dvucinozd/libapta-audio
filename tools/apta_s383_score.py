# SPDX-License-Identifier: Apache-2.0
"""Diagnostic alignment only. Preserve the original S382 transfer verdict."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
from zipfile import ZipFile

import mido
import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s369_score import sync
from apta_s382_capture import members
from apta_s382_score import grade
from apta_s383_render import inventory


def align(onset, notes, seconds):
    x = np.asarray(onset, dtype=float)
    require(np.isfinite(x).all() and (x >= 0).all(), 'onset')
    bins = np.unique(np.rint(np.asarray(notes)*100).astype(int))
    ends = np.rint(np.linspace(0, seconds*100, 5)).astype(int)
    quarters = []
    failures = set()
    for lo, hi in zip(ends[:-1], ends[1:]):
        idx = bins[(bins >= lo) & (bins < min(hi, len(x)))] - lo
        lag, peak = sync(x[lo:hi].copy(), idx/100) if len(idx) else (None, 0.)
        quarters.append(dict(count=len(idx), lag=lag, peak=peak))
        if len(idx) < 8:
            failures.add('sparse')
        if peak < .10:
            failures.add('weak')
        if lag is None or abs(lag) > 70:
            failures.add('lag')
    lags = [q['lag'] for q in quarters if q['lag'] is not None]
    if lags and max(lags)-min(lags) > 40:
        failures.add('spread')
    return dict(quarters=quarters, failures=sorted(failures))


def check(song, row, onset):
    ppq = song.ticks_per_beat
    if ppq <= 0 or song.type not in (0, 1):
        return None, dict(failures=['format'])
    tick, notes, tempos = 0, [], []
    for msg in song.merged_track:
        tick += msg.time
        if msg.type == 'set_tempo':
            tempos.append((tick, msg.tempo))
        if msg.type == 'note_on' and msg.velocity:
            notes.append(tick)
    if (not tempos or tempos[0][0] or tempos[0][1] <= 0 or
            len({v for _, v in tempos}) != 1 or tick < 16*ppq):
        return None, dict(failures=['clock'])
    tempo = tempos[0][1]
    scale = tempo/(ppq*1e6)
    if row['n']/48000 + .070 < tick*scale:
        return None, dict(failures=['truncated'])
    result = align(onset, np.asarray(notes)*scale, tick*scale)
    return (None if result['failures'] else tempo), result


def score(folder, data, digest, source):
    require(sha(data) == digest, 'render')
    original = (folder/'scores.json').read_bytes()
    require(sha(original) == '95c619b0b5ed8d99291cba6f2b32e286bb8cdd963234537a5386281530f5ef84',
            'S382 scores')
    signals = iter(json.loads(data))
    rows = []
    for name, row, old in zip(members(source), inventory(folder), json.loads(original), strict=True):
        require(row['reason'] == old['reason'], 'decision')
        if row['reason'] in ('duration', 'duplicate'):
            continue
        midi, signal = source.read(name), next(signals)
        require(sha(midi) == row['source'] and signal['pcm'] == row['pcm'] and
                len(signal['onset']) == row['n']//480, 'pair')
        tempo, result = check(mido.MidiFile(file=io.BytesIO(midi)), row, signal['onset'])
        before = delivery(row['raw']).bpm_x100 if row['reason'] == 'bypass' else 0
        result.update(reason=row['reason'], prior=old['supported'], supported=tempo is not None,
                      before=grade(before, tempo), median=grade(before or row['median'], tempo),
                      after=grade(before or row['bpm'], tempo))
        if old['supported'] and tempo is not None:
            require(all(old[k] == result[k] for k in ('before', 'median', 'after')), 'grade')
        rows.append(result)
    require(next(signals, None) is None and len(rows) == 107, 'coverage')
    return rows


def gate(rows):
    proposals = [r for r in rows if r['reason'] == 'accepted']
    return len(proposals) == 6 and all(r['after'] == 'correct' for r in proposals)


def report(rows):
    print('support transitions', Counter((r['prior'], r['supported']) for r in rows))
    print('failures', Counter(f for r in rows for f in r['failures']))
    for label, group in [('existing', [r for r in rows if r['reason'] == 'bypass']),
                         ('missing', [r for r in rows if r['reason'] != 'bypass']),
                         ('added', [r for r in rows if r['reason'] == 'accepted'])]:
        print(label, Counter(r['supported'] for r in group))
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in group))
    print('positive diagnostic', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('render', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with ZipFile(args.folder/'source.zip') as archive:
        records = score(args.folder, args.render.read_bytes(), args.digest, archive)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    report(records)
