# SPDX-License-Identifier: Apache-2.0
"""Post-score description of competing correlation peaks. Never regrade BPM."""
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import mido
import numpy as np

from apta_s341 import require, sha
from apta_s382_capture import members
from apta_s383_render import inventory


def describe(folder, source, signals, scores):
    ratios, errors = [], []
    for name, row in zip(members(source), inventory(folder), strict=True):
        if row['reason'] in ('duration', 'duplicate'):
            continue
        signal, result = next(signals), next(scores)
        require(signal['pcm'] == row['pcm'] and result['reason'] == row['reason'], 'pair')
        if row['reason'] != 'accepted':
            continue
        song = mido.MidiFile(file=io.BytesIO(source.read(name)))
        tick, notes = 0, []
        for msg in song.merged_track:
            tick += msg.time
            if msg.type == 'note_on' and msg.velocity:
                notes.append(tick)
            if msg.type == 'set_tempo':
                period = msg.tempo/1000
        scale = period/(10*song.ticks_per_beat)
        bins = np.unique(np.rint(np.asarray(notes)*scale).astype(int))
        ends = np.rint(np.linspace(0, tick*scale, 5)).astype(int)
        for lo, hi, q in zip(ends[:-1], ends[1:], result['quarters'], strict=True):
            if abs(q['lag']) <= 70:
                continue
            x = np.asarray(signal['onset'][lo:hi])
            y = np.zeros_like(x)
            y[bins[(bins >= lo) & (bins < hi)]-lo] = 1
            ratios.append(float(np.corrcoef(x, y)[0, 1]/q['peak']))
            step = period/4
            errors.append(abs(q['lag']-round(q['lag']/step)*step))
    print('distant peaks', len(errors), 'within 10ms of sixteenth', sum(e <= 10 for e in errors))
    print('zero / best correlation min, median, max', np.percentile(ratios, [0, 50, 100]))


if __name__ == '__main__':
    base = Path(sys.argv[1])
    streams = []
    for path, digest in zip(sys.argv[2:], [
        '52b90e376b061b452a01cdc00bfd37c47b7193c700df6d0fb9aa9e9a2a45c718',
        '0ae77e1555a409a7fc07147895808d6c2a7b00c17fa5d41ba5d7dfb5ac07f867'
    ], strict=True):
        data = Path(path).read_bytes()
        require(sha(data) == digest, 'input')
        streams.append(iter(json.loads(data)))
    with ZipFile(base/'source.zip') as archive:
        describe(base, archive, *streams)
