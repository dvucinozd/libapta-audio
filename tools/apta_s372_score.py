# SPDX-License-Identifier: Apache-2.0
"""Score frozen S372 predictions with the unchanged S356 and S370 metrics."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path

from apta_rekordbox_grid import read_reference, score
from apta_s341 import local, read, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s366_capture import cohort
from apta_s370_capture import disputed
from apta_s370_phase import timing, frozen


def compare(d, row, duration):
    beats = tuple(map(tuple, row['beats']))
    require(len(beats) == len(d.beats) and all(
        0 <= t < duration and p == old[1] and bpm > 0
        for (t, p, bpm), old in zip(beats, d.beats)), 'geometry')
    require(all(a[0] < b[0] for a, b in zip(beats, beats[1:])), 'beat order')
    if row['info']['reason'] != 'adapted':
        require(beats == d.beats, 'fallback changed')
    return replace(d, beats=beats)


def gate(rows):
    failures = Counter()
    for r in rows:
        old, new = r['dat']
        if old['grid_ok'] and r['changed']:
            failures['changed control'] += 1
        for key in ('grid_ok', 'joint'):
            if old[key] and not new[key]:
                failures['lost '+key] += 1
        for before, after in r['models']:
            if before['passed'] and not after['passed']:
                failures['lost model pass'] += 1
            if r['group'] == 'drift' and (
                    not after['passed'] or after['whole'] <= before['whole']):
                failures['target missed'] += 1
    return failures


def evaluate(base, path, digest):
    verify(base)
    data = path.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    controls = frozen(base / 's366-20261214',
                      'f9db6864ccd36c21a66b39de1b6d174b49a3b30962ca7c34ef81e58947d2c0e4', 17)
    cases = frozen(base / 's370-20261214',
                   'fa28dfb6bcac99112d9dfc68c71b55684c791af357aa5e77dbcdbf765365617f', 9)
    prior = (base / 's371-20261214/scores.json').read_bytes()
    require(sha(prior) == '5249addabd1f7aaa8a9008aef41422e3417c64233bef4308512c015c3ee5e028',
            'S371 scores')
    pairs = {}
    for (i, _, row), cap, prev in zip(cohort(base)+disputed(base), controls+cases,
                                      json.loads(prior), strict=True):
        require(i == prev['index'] and cap['pcm'] == row['pcm'], 'wrong pair')
        pairs[i] = (prev['group'], [[round(t*1000) for t in cap[k][0]]
                                    for k in ('beat_this', 'madmom')])
    original = read(base / 's356-20261213/scored.json')
    grids = [(i, item, row, s['raw']) for (i, item, row), s in
             zip(songs(base), original, strict=True) if delivery(row['raw']).beats]
    rows = []
    for (i, item, row, old), pred in zip(grids, json.loads(data), strict=True):
        require(pred['pcm'] == row['pcm'], 'wrong capture')
        dat = local(item['dat']).read_bytes()
        require(sha(dat) == row['dat'], 'reference changed')
        ref = read_reference(dat, row['n'], 48000)
        d = delivery(row['raw'])
        out = compare(d, pred, ref.duration_ms)
        scores = [score(v, ref) for v in (d, out)]
        require(scores[0]['grid_ok'] == old['passed'] and scores[0]['joint'] == old['joint'],
                'baseline changed')
        group, events = pairs.get(i, ('other', []))
        models = [[timing(e, [b[0] for b in v.beats], ref.duration_ms) for v in (d, out)]
                  for e in events]
        rows.append(dict(index=i, group=group, info=pred['info'], changed=d != out,
                         dat=scores, models=models))
    require(len(rows) == 52 and sum(len(r['models']) for r in rows) == 52 and
            sum(r['group'] == 'drift' for r in rows) == 1, 'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = evaluate(args.base, args.capture, args.digest)
    with args.output.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(Counter(r['info']['reason'] for r in rows))
    print('vetoes', gate(rows))
    for j in (0, 1):
        print('grid, joint, model passes',
              sum(bool(r['dat'][j]['grid_ok']) for r in rows),
              sum(bool(r['dat'][j]['joint']) for r in rows),
              sum(p[j]['passed'] for r in rows for p in r['models']))
