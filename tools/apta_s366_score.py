# SPDX-License-Identifier: Apache-2.0
"""Compare frozen development captures to the four possible S341 bar rotations."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_rekordbox_grid import _f1, read_reference
from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s366_capture import cohort


def rotation_scores(grid, bars):
    return [_f1([t for t, p, _ in grid if p == phase], bars) for phase in range(4)]


def evidence(grid, beats, bars, duration):
    require(all(a < b for seq in (beats, bars) for a, b in zip(seq, seq[1:])), 'order')
    beat_f1 = _f1([t for t, _, _ in grid], beats)
    scores = rotation_scores(grid, bars)
    best, second = sorted(scores, reverse=True)[:2]
    phase = scores.index(best)
    halves = []
    for late in (False, True):
        halves.append(rotation_scores([e for e in grid if (e[0]*2 >= duration) == late],
                                      [t for t in bars if (t*2 >= duration) == late]))
    stable = all(h[phase] >= .60 and h[phase] > max(h[:phase]+h[phase+1:]) for h in halves)
    ok = beat_f1 >= .80 and best >= .70 and best-second >= .20 and stable
    return dict(beat=beat_f1, scores=scores, halves=halves, vote=phase if ok else None)


def classify(rb, a, b):
    if a is None or b is None or a != b:
        return 'unresolved'
    if a == rb == 0:
        return 'both'
    if a == 0:
        return 'S341'
    if a == rb:
        return 'Rekordbox'
    return 'neither'


def evaluate(base, folder, frozen):
    verify(base)
    files = sorted(folder.glob('*.json'))
    require(len(files) == 18, 'capture count')
    digest = sha(''.join(f'{sha(p.read_bytes())}  events/{p.name}\n' for p in files).encode())
    require(digest == frozen, 'unfrozen events')
    results = []
    for j, (i, _, row) in enumerate(cohort(base)):
        r = read(folder / f'{j}.json')
        require(row['pcm'] == r['pcm'], 'wrong PCM')
        data = (base / f's356-20261213/refs/{i}.dat').read_bytes()
        require(sha(data) == row['dat'], 'reference changed')
        ref = read_reference(data, row['n'], 48000)
        d = delivery(row['raw'])
        require(d.meter == ref.numerator == 4, 'unsupported meter')
        rb_scores = rotation_scores(d.beats, ref.bars)
        require(max(rb_scores) >= .8, 'ambiguous reference')
        rb = rb_scores.index(max(rb_scores))
        result = dict(index=i, rb=rb, rb_scores=rb_scores)
        for key in ('beat_this', 'madmom'):
            beats, bars = [[round(t*1000) for t in events] for events in r[key]]
            result[key] = evidence(d.beats, beats, bars, row['n']/48)
            result[key]['direct_rb'] = _f1(bars, ref.bars)
        result['supports'] = classify(rb, result['beat_this']['vote'], result['madmom']['vote'])
        results.append(result)
    require(sum(bool(r['rb']) for r in results) == 9, 'wrong split')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('frozen')
    parser.add_argument('private_json', type=Path)
    args = parser.parse_args()
    rows = evaluate(args.base, args.folder, args.frozen)
    with args.private_json.open('x') as out:
        json.dump(rows, out, indent=2)
    print(Counter((bool(r['rb']), r['supports']) for r in rows))
