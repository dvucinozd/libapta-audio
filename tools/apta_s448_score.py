# SPDX-License-Identifier: Apache-2.0
"""S448. Diagnostic comparisons only, never replace a delivered beat."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require, sha, songs
from apta_s341_audit import delivery
from apta_s370_phase import audit, frozen, timing
from apta_s386_capture import bound
from apta_s429_score import assess
from apta_s446_score import evaluate, references
from apta_s448_capture import DJ, WEIGHTS

S446 = 'eb80a92a03ebcda62c24af8a877ad4c3c49f01fa527d8528e4b7d0843c622dfc'
REPORT = 'c80a5097c97da1ca7efc95bfc1ad5084bee0c7480d0457a70401a2f9af736d8d'
S370 = 'fa28dfb6bcac99112d9dfc68c71b55684c791af357aa5e77dbcdbf765365617f'


def diagnose(grid, ref, duration):
    original = timing(grid, ref, duration)
    require(len(grid) > 1 and len(ref) > 1, 'short clock')
    # Never reassign the reference index at a half-beat crossing.
    first = min(range(len(ref)), key=lambda j: abs(grid[0]-ref[j]))
    parts = [[] for _ in range(4)]
    for t, target in zip(grid, ref[first:]):
        require(0 <= t < duration, 'beat extent')
        parts[int(4*t/duration)].append(t-target)
    require(all(parts), 'unmatched quarter')
    offsets = list(map(median, parts))
    drift = abs(offsets[-1]-offsets[0]) > 70
    adjusted = timing([t-offsets[0] for t in grid], ref, duration)
    midpoint = timing([round((a+b)/2) for a, b in zip(grid, grid[1:])], ref, duration)
    return dict(original=original, offsets=offsets, drift=drift, midpoint=midpoint['passed'],
                constant=min(adjusted['quarters'][1:]) >= .70)


def model_votes(events, grid, ref, duration):
    mid = [round((a+b)/2) for a, b in zip(grid, grid[1:])]
    require(len(events) == 2, 'two estimators required')
    targets = [('grid', grid), ('middle', mid), ('reference', ref)]
    return [{name: timing(seq, target, duration)['passed'] for name, target in targets}
            for seq in events]


def support(votes):
    first, second = votes
    return {k: v and second[k] for k, v in first.items()}


def model_split(rows):
    # Post-audit diagnostic. Do not change the joint evidence rule.
    groups = defaultdict(Counter)
    for r in rows:
        if 'models' not in r:
            continue
        category = 'controls' if r['original']['passed'] else 'disagreements'
        names = ['+'.join(k for k, v in vote.items() if v) or 'none' for vote in r['models']]
        groups[category][' / '.join(names)] += 1
    return groups


def group_report(rows):
    failures = [r for r in rows if not r['original']['passed']]
    def pattern(r):
        return '+'.join(k for k in ('drift', 'midpoint', 'constant') if r[k]) or 'unresolved'

    def votes(r):
        return '+'.join(k for k in ('grid', 'middle', 'reference', 'aligned') if r['votes'].get(k)) or 'none'

    return dict(grids=len(rows), failed=len(failures),
                controls=Counter(pattern(r) for r in rows if r['original']['passed']),
                disagreements=Counter(pattern(r) for r in failures),
                whole_failed=sum(r['original']['whole'] < .80 for r in failures),
                quarters_failed=[sum(r['original']['quarters'][i] < .70 for r in failures)
                                 for i in range(4)],
                model_controls=Counter(votes(r) for r in rows if r['original']['passed'] and 'votes' in r),
                evidence=Counter('/'.join((r['origin'], pattern(r), votes(r))) for r in failures),
                ordinal_only=sum(r['ordinal_only'] for r in rows))


def run(base, path, digest):
    data = json.loads(bound(Path('delivery.json'), S446))
    check = evaluate(base, data, path)
    require(sha(json.dumps(check, sort_keys=True, allow_nan=False, indent=2).encode()) == REPORT,
            'S446 score mismatch')
    with path.open() as f:
        labels = {r['track']: r for r in csv.DictReader(f)}
    dj = json.loads(bound(Path('capture.json'), DJ))
    dat = {i: row['pcm'] for i, _, row in songs(base)}
    earlier = audit(base, base/'s370-20261214', S370)
    prior = {dat[r['index']]: r for r in earlier}
    bound(Path('events/weights.json'), WEIGHTS)
    cases = frozen(Path('.'), digest, 10)
    rows = defaultdict(list)
    selected = {False: [], True: []}
    for group, row, ref, args in references(base, labels, dj):
        d = delivery(row['raw'])
        if not d.beats:
            continue
        grade = assess(d, ref, *args)
        grid = [t for t, _, _ in d.beats]
        detail = diagnose(grid, ref.beats, ref.duration_ms)
        passed = grade['passed']
        require(passed == detail['original']['passed'] and grade['match'], 'timing parity')
        detail['ordinal_only'] = bool(grade.get('meter_grid') and not grade['joint'])
        rows[group].append(detail)
        if group == 'dj':
            selected[passed].append((row['pcm'], grid, ref, detail))
            detail['origin'] = 'anchor' if grade['anchor'] else 'off-anchor'
        elif row['pcm'] in prior:
            item = prior.pop(row['pcm'])
            require(passed == (item['group'] == 'control'), 'S370 grade')
            detail['origin'] = item['group']
            detail['votes'] = {('reference' if k == 'dat' else k): v['both']
                               for k, v in item['result'].items()}
    require(not prior and len(selected[False]) == 5, 'case coverage')
    for (pcm, grid, ref, detail), cap in zip(selected[False]+selected[True][:5], cases, strict=True):
        require(pcm == cap['pcm'], 'DJ PCM mismatch')
        events = [[round(t*1000) for t in cap[k][0]] for k in ('beat_this', 'madmom')]
        detail['models'] = model_votes(events, grid, ref.beats, ref.duration_ms)
        detail['votes'] = support(detail['models'])
    out = {k: group_report(v) for k, v in rows.items()}
    require([(r['grids'], r['failed'], r['ordinal_only']) for r in (out['dj'], out['dat'])]
            == [(50, 5, 9), (52, 9, 9)], 'grade inventory')
    out['dj']['model_split'] = model_split(rows['dj'])
    return out


if __name__ == '__main__':
    report = run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    with Path(sys.argv[4]).open('x') as out:
        json.dump(report, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
