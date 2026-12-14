# SPDX-License-Identifier: Apache-2.0
"""Score S373 after freezing all audio-only decisions."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path

import mido
import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s369_score import assess, clock, timeline
from apta_s370_phase import timing
from apta_s372_score import compare
from apta_s373_capture import archive, control_rows, CONTROLS, DIGEST


def reference_type(times):
    require(len(times) >= 16 and np.all(np.diff(times) > 0), 'invalid beat list')
    axis = np.arange(len(times))
    err = np.abs(np.polyval(np.polyfit(axis, times, 1), axis)-times)
    return 'stable' if np.percentile(err, 90) <= 70 else 'variable'


def evaluate(row, truth):
    d = delivery(row['raw'])
    duration = row['n']/48
    adapted = compare(d, row, duration)
    scores = [timing([t for t, _, _ in v.beats], truth, duration) for v in (d, adapted)]
    return dict(reference=reference_type(truth), scores=scores)


def midi_truth(z, name, row, old):
    folder = str(Path(row['path']).parent)+'/'
    paths = ([folder+'all_src.mid'] if name == 'baby' else
             [p for p in z.namelist() if p.startswith(folder) and p.endswith('.mid')])
    files = [mido.MidiFile(file=io.BytesIO(z.read(p))) for p in paths]
    status = assess(old, files)
    if status['status'] != 'supported':
        return None
    tempo = next(t for t, _, _ in map(timeline, files) if t)
    duration = row['n']/48000
    count = int(duration*1e6/min(v for _, v in tempo))+2
    return [round(t*1000) for t in clock(tempo, np.arange(count)) if t < duration]


def live_truth(z, path):
    key = 'candombe_annotations/without_bar_number/'+Path(path).stem+'.beats'
    return [round(float(line.split()[0])*1000) for line in z.read(key).splitlines()
            if line.strip()]


def score(base, name, digest):
    data = Path(name+'-frozen.json').read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    rows = json.loads(data)
    if name == 'live':
        source = archive(Path('labels.zip'), 'f78aff60aa413cb4960c0c77cc31c243')
        original = [None]*35
    else:
        source = archive(base/'s369-20261214'/(name+'.zip'), DIGEST[name])
        original = control_rows(base, name)
    results = []
    with source as z:
        for row, old in zip(rows, original, strict=True):
            if 'raw' not in row:
                results.append(dict(reference='duration', reason='excluded', changed=False))
                continue
            d = delivery(row['raw'])
            out = compare(d, row, row['n']/48)
            if old is not None:
                require(row['pcm'] == old['pcm'] and row['raw'] == old['raw'], 'control')
            truth = live_truth(z, row['path']) if old is None else midi_truth(z, name, row, old)
            result = evaluate(row, truth) if truth is not None else dict(reference='unknown')
            results.append(dict(result, reason=row['info']['reason'], grid=bool(d.beats),
                                bpm=bool(d.bpm_x100), changed=d != out))
    return results


def verdict(groups):
    gains = 0
    for name, rows in groups.items():
        for r in rows:
            if 'scores' not in r:
                if r['changed']:
                    return 'unsupported change'
                continue
            before, after = r['scores']
            if before['passed'] and not after['passed']:
                return 'lost grid'
            if r['reference'] == 'stable' and before['passed'] and r['changed']:
                return 'stable regression'
            if name == 'live' and r['reference'] == 'variable':
                gains += int(after['passed'] and not before['passed'])
    return 'development pass' if gains else 'no qualifying gain'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('digests', nargs=3, help='music, baby, live SHA-256 in order')
    args = parser.parse_args()
    groups = {name: score(args.base, name, h)
              for name, h in zip((*CONTROLS, 'live'), args.digests, strict=True)}
    with Path('scores.json').open('x') as out:
        json.dump(groups, out, allow_nan=False)
    for name, rows in groups.items():
        print(name, Counter((r['reference'], r.get('grid'), r['reason'],
                             tuple(s['passed'] for s in r.get('scores', []))) for r in rows))
    print(verdict(groups))
