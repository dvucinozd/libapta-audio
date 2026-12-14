# SPDX-License-Identifier: Apache-2.0
"""Private S370 timing audit. No detector output is altered."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_rekordbox_grid import _f1, read_reference, score
from apta_s341 import local, read, require, sha, verify
from apta_s341_audit import delivery
from apta_s366_capture import cohort
from apta_s370_capture import disputed


def timing(events, target, duration):
    require(all(a < b for seq in (target, events) for a, b in zip(seq, seq[1:])),
            'unordered timestamps')
    whole = _f1(events, target)
    quarters = []
    for q in range(4):
        lo, hi = duration*q/4, duration*(q+1)/4
        quarters.append(_f1([t for t in events if lo <= t < hi],
                            [t for t in target if lo <= t < hi]))
    return dict(whole=whole, quarters=quarters, passed=whole >= .8 and min(quarters) >= .7)


def compare(grid, reference, lag, duration, events):
    middle = [round((a+b)/2) for a, b in zip(grid, grid[1:])]
    targets = dict(grid=grid, middle=middle, dat=reference,
                   aligned=[t-lag for t in reference])
    results = {}
    for key, target in targets.items():
        models = [timing(seq, target, duration) for seq in events]
        results[key] = dict(models=models, both=all(m['passed'] for m in models))
    return results


def frozen(folder, digest, count):
    manifest = (folder / 'frozen.sha').read_bytes()
    require(sha(manifest) == digest, 'manifest mismatch')
    hashes = {path: h for h, path in (line.split() for line in manifest.decode().splitlines())}
    rows = []
    for j in range(count):
        name = f'events/{j}.json'
        data = (folder / name).read_bytes()
        require(sha(data) == hashes[name], 'changed events')
        rows.append(json.loads(data))
    return rows


def attribution(record):
    rivals = [p for p in record['peaks'] if p['point'] != record['phase'] and p['midpoint']]
    if not rivals:
        return 'no midpoint'
    rival, = rivals
    if rival['product'] > 0:
        return 'outscored'
    at, best = rival['support'][-1]
    require(at < 1.2 or at < .60 * best, 'unexplained rejection')
    return 'weak' if at < 1.2 else 'relative'


def audit(base, folder, digest):
    verify(base)
    log = (base / 's363-20261213/origin-all.log').read_bytes()
    require(sha(log) == 'ae78c751d78acd4cb3bd886ba4652d448938e78aa1ed550ab64ef15ce72dcc37',
            'changed lag log')
    lags = {int(p[0]): (int(p[3]), p[5] == 'True')
            for p in map(str.split, log.decode().splitlines()) if p[0].isdigit()}
    controls = frozen(base / 's366-20261214',
                      'f9db6864ccd36c21a66b39de1b6d174b49a3b30962ca7c34ef81e58947d2c0e4', 17)
    cases = frozen(folder, digest, 9)
    trace = (folder / 'probe/trace.json').read_bytes()
    require(sha(trace) == '4be156b1c2ac1b662fd5d8b27da49279a2ec71003fbe119b8d1bfec33f3a985d',
            'changed trace')
    causes = {r['index']: attribution(r) for r in json.loads(trace)}
    require(len(causes) == 52 and causes.keys() == lags.keys(), 'trace coverage')
    failed = {i for i, _, _ in disputed(base)}
    print(Counter(('passing' if i not in failed else 'clock' if lags[i][1] else 'remaining',
                   cause) for i, cause in causes.items()))
    rows = []
    for control, sources, captures in [(True, cohort(base), controls),
                                       (False, disputed(base), cases)]:
        for (i, item, row), capture in zip(sources, captures, strict=True):
            require(row['pcm'] == capture['pcm'], 'wrong recording')
            data = local(item['dat']).read_bytes()
            require(sha(data) == row['dat'], 'reference changed')
            ref = read_reference(data, row['n'], 48000)
            d = delivery(row['raw'])
            require(score(d, ref)['grid_ok'] == control, 'baseline mismatch')
            lag, recovered = lags[i]
            group = 'control' if control else 'clock' if recovered else 'remaining'
            grid = [t for t, _, _ in d.beats]
            events = [[round(t*1000) for t in capture[k][0]] for k in ('beat_this', 'madmom')]
            result = compare(grid, ref.beats, lag, ref.duration_ms, events)
            rows.append(dict(index=i, group=group, cause=causes[i], result=result))
    require(Counter(r['group'] for r in rows) == dict(control=17, clock=4, remaining=5),
            'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('digest')
    args = parser.parse_args()
    rows = audit(args.base, args.folder, args.digest)
    with (args.folder / 'scores.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(Counter((r['group'], tuple(k for k, v in r['result'].items() if v['both']))
                  for r in rows))
