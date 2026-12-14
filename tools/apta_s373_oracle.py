# SPDX-License-Identifier: Apache-2.0
"""Label-derived S373 reachability diagnostic only. Never a detector score."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np

from apta_phase_overlap import Delivery
from apta_s341 import require, sha
from apta_s341_audit import delivery, flux
from apta_s370_phase import timing
from apta_s373_capture import archive, tracker
from apta_s373_score import live_truth


def seed(truth, duration):
    if len(truth) < 16 or np.any(np.diff(truth) <= 0):
        return None
    period, intercept = np.polyfit(np.arange(len(truth)), truth, 1)
    if not 200 <= period <= 1500:
        return None
    bpm = round(6000000/period)
    times = np.rint(np.arange(intercept % period-period, duration, period)).astype(int)
    beats = tuple((int(t), 65535, bpm) for t in times if 0 <= t < duration)
    if not 1 <= len(beats) <= 3072:
        return None
    return Delivery(bpm, 0, beats)


def probe(row, truth, audio, tmp):
    if 'raw' not in row:
        return dict(reason='duration')
    duration = row['n']/48
    d = seed(truth, duration)
    if d is None:
        return dict(reason='no seed')
    src, wav = tmp/'source.flac', tmp/'input.wav'
    src.write_bytes(audio.read(row['path']))
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1',
                    '-i', str(src), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le',
                    str(wav)], timeout=90, check=True)
    with wave.open(str(wav)) as f:
        pcm = f.readframes(f.getnframes())
    require(sha(pcm) == row['pcm'], 'different PCM')
    out, info = tracker.track(d, flux(pcm)[:, 0], duration)
    return dict(info, actual=bool(delivery(row['raw']).beats),
                clocks=[[t for t, _, _ in v.beats] for v in (d, out)])


def run(digest):
    data = Path('live-frozen.json').read_bytes()
    require(sha(data) == digest, 'live capture mismatch')
    require(sha(Path(tracker.__file__).read_text().encode()) ==
            'd9837b9132561f7956e767f26c9e778a9775ae42e7467998aa22754c47a3aed5',
            'changed tracker')
    rows = json.loads(data)
    with archive(Path('labels.zip'), 'f78aff60aa413cb4960c0c77cc31c243') as z:
        labels = [live_truth(z, r['path']) for r in rows]
    with archive(Path('audio.zip'), 'ccd7f437024807b1a52c0818aa0b7f06') as audio, \
            tempfile.TemporaryDirectory() as work:
        probes = [probe(r, t, audio, Path(work)) for r, t in zip(rows, labels, strict=True)]
    with Path('oracle.json').open('x') as out:
        json.dump(probes, out, allow_nan=False)
    results = []
    for r, truth, p in zip(rows, labels, probes, strict=True):
        results.append(dict(reason=p['reason'], actual=p.get('actual'),
                            scores=[timing(c, truth, r['n']/48) for c in p.get('clocks', [])]))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('digest')
    args = parser.parse_args()
    results = run(args.digest)
    with Path('oracle-scores.json').open('x') as out:
        json.dump(results, out, allow_nan=False)
    print(Counter((r['reason'], r['actual'], tuple(s['passed'] for s in r['scores']))
                  for r in results))
