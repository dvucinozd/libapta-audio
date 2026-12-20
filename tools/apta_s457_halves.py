# SPDX-License-Identifier: Apache-2.0
"""Capture label-blind S452 raw peaks on non-overlapping PCM halves."""
from itertools import islice
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, sample, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s451_capture import sources
from apta_s452_capture import maxima
from apta_s453_peaks import select
from apta_s455_capture import EXE


def split(n):
    require(n >= 2, 'clip length')
    return [(0, n//2), (n//2, n-n//2)]


def peaks(lines):
    require(lines, 'empty trace')
    winners = maxima(lines)
    raw = [float(s.split()[2]) for s in lines if s.startswith('raw ')]
    if not raw:
        require(lines[-1] in ('stop short', 'stop silence'), 'missing raw')
        return None
    result = select(raw)['peaks']
    require((result or [0])[0] == winners[1], 'raw maximum')
    return result


def recurring(k, halves):
    require(len(halves) == 2, 'half count')
    return all(any(abs(j/k-1) <= .025 for j in (part or [])) for part in halves)


def capture(base):
    verify(base)
    exe = base/'s452-20261220/retry/probe/target/release/wav-audit'
    bound(exe, EXE)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        half = Path(tmp)/'half.wav'
        for _, row, wav in islice(sources(base, Path(tmp)), 740):
            parts = []
            for start, count in split(row['frames']):
                sample(wav, half, count, start)
                lines = run([exe, half]).stderr.decode().splitlines()
                parts.append(peaks(lines))
            rows.append(dict(pcm=row['pcm'], halves=parts))
            if len(rows) % 100 == 0:
                print(len(rows), flush=True)
    require(len(rows) == 740, 'clip count')
    return rows


if __name__ == '__main__':
    rows = capture(Path(sys.argv[1]))
    with Path('halves.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
