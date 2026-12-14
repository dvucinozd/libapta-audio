# SPDX-License-Identifier: Apache-2.0
"""Attribute S375 failures using nested label-assisted ceilings, never predictions."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s374_score import label, metrics
from apta_s375_score import references, scaled

SCALES = (.5, 1., 2.)


def choices(win, rate):
    def match(candidates, scales):
        return next((k for k in scales for v in candidates
                     if v is not None and 40 <= k*v <= 300 and label(k*v, rate) == 'ok'), None)

    factor = match([win['path']], SCALES)
    peaks = factor is not None or match(win['peaks'], [1]) is not None
    octaves = peaks or match(win['peaks'], SCALES) is not None
    weak = octaves or match(win['all_peaks'], SCALES) is not None
    return factor, dict(local=factor is not None, peaks=peaks, octaves=octaves, weak=weak,
                        perfect_supported=win['path'] is not None,
                        perfect_gaps=octaves or win['path'] is None)


def gaps(windows):
    counts = Counter()
    i = 0
    while i < len(windows):
        if windows[i]['path'] is not None:
            i += 1
            continue
        j = i
        while j < len(windows) and windows[j]['path'] is None:
            j += 1
        kind = 'edge' if i == 0 or j == len(windows) else 'interior'
        counts[kind+'_runs'] += 1
        counts[kind+'_windows'] += j-i
        counts['quiet'] += sum(w['db'] <= -60 for w in windows[i:j])
        i = j
    return counts


def analyze(row, truth, duration):
    windows = row['windows']
    path = [w['path'] for w in windows]
    global_scores = {k: scaled(path, k, truth, duration) for k in SCALES
                     if all(40 <= k*v <= 300 for v in path if v is not None)}
    fixed = scaled([row['median']]*len(path), 1., truth, duration)
    group = ('reachable' if any(r['passed'] for r in global_scores.values())
             else 'coverage' if row['reason'] == 'coverage' else 'selection')
    votes = {}
    counts = Counter()
    rates = []
    t = np.asarray(truth)
    prev = None
    gap = False
    for i, win in enumerate(windows):
        start = i*3000
        events = t[(t >= start) & (t < start+12000)]
        if len(events) < 6 or events[-1]-events[0] < 8000:
            counts['unknown'] += 1
            prev, gap = None, False
            continue
        rate = 60000/np.polyfit(np.arange(len(events)), events, 1)[0]
        rates.append(rate)
        q = int((start+6000)*4/duration)
        factor, options = choices(win, rate)
        for key, ok in options.items():
            votes.setdefault(key, []).append((q, 'ok' if ok else 'other'))
        counts['valid'] += 1
        if win['path'] is None:
            counts['missing'] += 1
            counts['weak_hit'] += int(options['weak'])
            gap = True
            continue
        if factor is not None and prev is not None:
            counts['restart_pairs' if gap else 'pairs'] += 1
            if factor != prev:
                counts['restart_changes' if gap else 'changes'] += 1
        prev, gap = factor, False
    require(rates and len(rates) == sum(global_scores[1.]['counts'].values()), 'window mismatch')
    return dict(group=group, baseline=global_scores[1.], median=fixed,
                ceilings={k: metrics(v) for k, v in votes.items()},
                span=float(np.ptp(rates)), gaps=dict(gaps(windows)), counts=dict(counts))


def evaluate(base, capture, digest):
    verify(base)
    data = capture.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    old = (base/'s375-20261214/scores.json').read_bytes()
    require(sha(old) == '479ce5b544893941e2d2ca74b39dabb0db0444c7ded4a9d252b00b94cfa891f9',
            'changed scores')
    prior = [r for r in json.loads(old) if r['name'] == 'full' and not r['preserved']]
    pairs = ((r, t) for r, t in references(base, 'full') if not delivery(r['raw']).bpm_x100)
    results = []
    for (r, truth), cap, frozen in zip(pairs, json.loads(data), prior, strict=True):
        require(r['pcm'] == cap['pcm'] and frozen['reason'] == cap['reason'], 'wrong pair')
        result = analyze(cap, truth, r['n']/48)
        require(result['baseline'] == frozen['baseline'], 'score mismatch')
        results.append(result)
    require(Counter(r['group'] for r in results) ==
            dict(reachable=24, coverage=21, selection=13), 'changed cohort')
    return results


def report(rows):
    for group in ('reachable', 'coverage', 'selection'):
        subset = [r for r in rows if r['group'] == group]
        print(group, len(subset), 'max DAT BPM span', max(r['span'] for r in subset))
        for key in ('counts', 'gaps'):
            print(sum((Counter(r[key]) for r in subset), Counter()))
        print('pass, correct windows', {key: (sum(s['passed'] for s in items),
                                             sum(s['counts'].get('ok', 0) for s in items))
              for key in subset[0]['ceilings']
              for items in [[r['ceilings'][key] for r in subset]]})
        print('baseline, median', Counter((r['baseline']['passed'], r['median']['passed'])
                                         for r in subset))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    results = evaluate(args.base, args.capture, args.digest)
    with args.output.open('x') as out:
        json.dump(results, out, allow_nan=False)
    report(results)
