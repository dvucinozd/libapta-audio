# SPDX-License-Identifier: Apache-2.0
"""Check timing origins on disputed S356 files. Output is private."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
from statistics import median
import tempfile

import numpy as np

from apta_rekordbox_grid import read_reference, score
from apta_s341 import decode, local, require, sha, songs, verify
from apta_s341_audit import delivery, tag


def alignment(x, y):
    # 150 Hz PWV3 frame height and audio RMS, identical overlap for each lag.
    n = min(len(x), len(y))
    width = 30
    require(n > 2*width, 'short waveform')
    mono = x[width:n-width].astype(float)
    mono -= mono.mean()
    wave = np.lib.stride_tricks.sliding_window_view(y[:n], len(mono))
    wave = wave.astype(float)
    wave -= wave.mean(1, keepdims=True)
    norm = np.linalg.norm(mono) * np.linalg.norm(wave, axis=1)
    require(np.all(norm > 0), 'silent waveform')
    corr = (wave @ mono) / norm
    peak = int(corr.argmax())
    return peak-width, round(float(corr[peak]), 3), round(float(corr[width]), 3)


def inspect(base, tmp):
    residuals = []
    counts = Counter()
    for i, item, row in songs(base):
        data = (base / f's356-20261213/refs/{i}.dat').read_bytes()
        require(sha(data) == row['dat'], 'cached DAT')
        ref = read_reference(data, row['n'], 48000)
        axis = np.arange(len(ref.beats))
        fit = np.polyfit(axis, ref.beats, 1)
        residuals.append(max(abs(np.polyval(fit, axis)-ref.beats)))
        d = delivery(row['raw'])
        scores = score(d, ref)
        if not d.beats:
            continue
        ext = local(item['dat']).with_suffix('.EXT').read_bytes()
        require(sha(ext) == row['ext'], 'EXT changed')
        y = np.frombuffer(tag(ext, b'PWV3')[1], dtype='u1') & 31
        pcm = np.frombuffer(decode(item, row, tmp / 'input.wav'), '<i2')
        audio = pcm[:len(pcm)//640*640].reshape(-1, 640).astype(float)
        x = np.mean(audio**2, axis=1)**.25
        n = min(len(x), len(y))
        shifts = [alignment(a, b) for a, b in zip(np.array_split(x[:n], 4),
                                                  np.array_split(y[:n], 4))]
        lag = round(median(s[0] for s in shifts)*1000/150)
        shifted = replace(d, beats=tuple((t+lag, p, b) for t, p, b in d.beats))
        after = score(shifted, ref)
        counts[scores['grid_ok'], after['grid_ok']] += 1
        print(i, round(60000/fit[0], 4), d.bpm_x100/100, lag, scores['grid_ok'],
              after['grid_ok'], after['joint'], shifts, flush=True)
    require(sum(counts.values()) == 52, 'grid coverage')
    print('original, shifted', counts)
    print('max linear residual ms', max(residuals))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    args = parser.parse_args()
    verify(args.base)
    with tempfile.TemporaryDirectory() as work:
        inspect(args.base, Path(work))
