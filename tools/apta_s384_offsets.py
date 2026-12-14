# SPDX-License-Identifier: Apache-2.0
"""Exploratory negative controls on S383 audio envelopes, without regrading."""
from collections import Counter
import io
from pathlib import Path
import sys
from zipfile import ZipFile

import mido
import numpy as np

from apta_s341 import require, sha
from apta_s382_capture import members
from apta_s383_render import inventory
from apta_s384_score import frozen, reference


def challenge(folder, source, signals, scores):
    counts = Counter()
    for name, row in zip(members(source), inventory(folder), strict=True):
        if row['reason'] in ('duration', 'duplicate'):
            continue
        data = source.read(name)
        signal, result = next(signals), next(scores)
        require(sha(data) == row['source'] and signal['pcm'] == row['pcm'] and
                row['reason'] == result['reason'], 'pair')
        song = mido.MidiFile(file=io.BytesIO(data))
        x = np.asarray(signal['onset'])
        t = np.arange(len(x))
        for label, src in [('early', t+15), ('late', t-15), ('stretch', t/1.01)]:
            warped = np.interp(src, t, x, left=0, right=0)
            tempo, _ = reference(song, row['n'], warped)
            counts[label, result['supported'], tempo is not None] += 1
    require(sum(counts.values()) == 321, 'coverage')
    return counts


if __name__ == '__main__':
    folder, render, scores = map(Path, sys.argv[1:])
    signals = frozen(render, '52b90e376b061b452a01cdc00bfd37c47b7193c700df6d0fb9aa9e9a2a45c718')
    rows = frozen(scores, '6e2912b3b00bac5d785846cb40bd8e6089c6bafbb3066a2f022121c1cbff8dbc')
    with ZipFile(folder/'source.zip') as archive:
        print(challenge(folder, archive, iter(signals), iter(rows)))
