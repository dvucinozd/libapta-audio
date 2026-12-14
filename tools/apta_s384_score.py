# SPDX-License-Identifier: Apache-2.0
"""Paired host diagnostic on frozen S383 envelopes and S382 submissions."""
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
from apta_s382_capture import members
from apta_s382_score import grade
from apta_s383_render import inventory
from apta_s384_align import align


def reference(song, frames, onset):
    ppq = song.ticks_per_beat
    if ppq <= 0 or song.type not in (0, 1):
        return None, dict(failures=['format'])
    tick, notes, tempos = 0, [], []
    for msg in song.merged_track:
        tick += msg.time
        if msg.type == 'set_tempo':
            tempos.append((tick, msg.tempo))
        if msg.type == 'note_on' and msg.velocity:
            notes.append((tick, msg.velocity))
    if (not tempos or tempos[0][0] or tempos[0][1] <= 0 or
            len({v for _, v in tempos}) != 1 or tick < 16*ppq):
        return None, dict(failures=['clock'])
    tempo = tempos[0][1]
    scale = tempo/(ppq*1e6)
    if frames/48000 + .070 < tick*scale:
        return None, dict(failures=['truncated'])
    end = round(tick*scale*100)
    midi = np.zeros(end)
    for position, velocity in notes:
        i = round(position*scale*100)
        if i < end:
            midi[i] += velocity
    audio = np.zeros(end)
    n = min(len(onset), end)
    audio[:n] = onset[:n]
    result = align(audio, np.sqrt(midi))
    return (None if result['failures'] else tempo), result


def frozen(path, digest):
    data = path.read_bytes()
    require(sha(data) == digest, 'input changed')
    return json.loads(data)


def evaluate(folder, signals, prior, source):
    rows = []
    for name, row in zip(members(source), inventory(folder), strict=True):
        if row['reason'] in ('duration', 'duplicate'):
            continue
        data = source.read(name)
        signal = next(signals)
        require(sha(data) == row['source'] and signal['pcm'] == row['pcm'] and
                len(signal['onset']) == row['n']//480, 'pair')
        tempo, result = reference(mido.MidiFile(file=io.BytesIO(data)), row['n'], signal['onset'])
        old = next(prior)
        require(old['reason'] == row['reason'], 'decision mismatch')
        before = delivery(row['raw']).bpm_x100 if row['reason'] == 'bypass' else 0
        result.update(prior=old['supported'], supported=tempo is not None, reason=row['reason'],
                      before=grade(before, tempo), median=grade(before or row['median'], tempo),
                      after=grade(before or row['bpm'], tempo))
        if old['supported'] and tempo is not None:
            require(all(result[k] == old[k] for k in ('before', 'median', 'after')), 'grade')
        rows.append(result)
    require(next(signals, None) is None and next(prior, None) is None and len(rows) == 107
            and sum(r['prior'] for r in rows) == 32, 'coverage')
    return rows


def gate(rows):
    proposals = [r for r in rows if r['reason'] == 'accepted']
    return (len(proposals) == 6 and all(r['after'] == 'correct' for r in proposals)
            and all(r['supported'] for r in rows if r['prior']))


def report(rows):
    print('support', Counter((r['prior'], r['supported']) for r in rows))
    for label, group in [('all', rows), ('existing', [r for r in rows if r['reason'] == 'bypass']),
                         ('missing', [r for r in rows if r['reason'] != 'bypass']),
                         ('added', [r for r in rows if r['reason'] == 'accepted'])]:
        print(label, Counter(f for r in group for f in r['failures']))
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in group))
    print('positive diagnostic', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('previous', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    envelopes = frozen(args.previous/'render.json',
                       '52b90e376b061b452a01cdc00bfd37c47b7193c700df6d0fb9aa9e9a2a45c718')
    scores = frozen(args.previous/'scores.json',
                    '0ae77e1555a409a7fc07147895808d6c2a7b00c17fa5d41ba5d7dfb5ac07f867')
    with ZipFile(args.folder/'source.zip') as archive:
        records = evaluate(args.folder, iter(envelopes), iter(scores), archive)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    report(records)
