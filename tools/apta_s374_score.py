# SPDX-License-Identifier: Apache-2.0
"""Private scoring for the frozen S374 tempo-only host diagnostic."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s370_phase import timing
from apta_s373_capture import archive, control_rows, DIGEST
from apta_s373_score import live_truth, midi_truth, reference_type
from apta_s374_tempo import inventory, HASHES


def label(rate, ref):
    if rate is None:
        return 'missing'
    for k, kind in [(1, 'ok'), (.5, 'half'), (2, 'double')]:
        if abs(rate-k*ref) <= .02*k*ref:
            return kind
    return 'other'


def metrics(rows):
    valid = [(q, k) for q, k in rows if k != 'unknown']
    counts = Counter(k for _, k in valid)
    quarters = [[k for j, k in valid if j == i] for i in range(4)]
    passed = counts['ok'] >= .8*len(valid) and all(
        q and q.count('ok') >= .7*len(q) for q in quarters)
    longest = run = 0
    for _, k in rows:
        run = 0 if k in ('ok', 'unknown') else run+1
        longest = max(longest, run)
    return dict(counts=dict(counts), passed=passed, longest=longest)


def assess(pred, truth, duration, fixed):
    require(len(pred) == (duration-12000)//3000+1, 'window count')
    t = np.asarray(truth)
    votes = {key: [] for key in ('fixed', 'raw', 'path', 'top3')}
    changes = {key: Counter() for key in votes}
    previous = None
    for i, win in enumerate(pred):
        start = i*3000
        events = t[(t >= start) & (t < start+12000)]
        q = int((start+6000)*4/duration)
        if len(events) < 6 or events[-1]-events[0] < 8000:
            previous = None
            for rows in votes.values():
                rows.append((q, 'unknown'))
            continue
        rate = 60000/np.polyfit(np.arange(len(events)), events, 1)[0]
        peaks = win['peaks']
        raw = peaks[0] if peaks else None
        best = next((p for p in peaks if label(p, rate) == 'ok'), raw)
        for key, value in [('fixed', fixed), ('raw', raw), ('path', win['path']), ('top3', best)]:
            k = label(value, rate)
            votes[key].append((q, k))
            if previous is not None and abs(rate-previous) >= .01*previous:
                changes[key][k] += 1
        previous = rate
    result = {}
    for key, rows in votes.items():
        result[key] = dict(metrics(rows), changes=dict(changes[key]))
    return result


def score(base, path, digest):
    data = path.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    captures = json.loads(data)
    scores = []
    for name in HASHES:
        items = [r for r in inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
        if name == 'live':
            source = archive(base/'s373-20261214/labels.zip', 'f78aff60aa413cb4960c0c77cc31c243')
            original = [None]*34
        else:
            source = archive(base/'s369-20261214'/(name+'.zip'), DIGEST[name])
            original = control_rows(base, name)
        with source as z:
            for row, cap, old in zip(items, captures[name], original, strict=True):
                require(row['pcm'] == cap['pcm'], 'wrong track')
                truth = live_truth(z, row['path']) if old is None else midi_truth(z, name, row, old)
                windows = cap['windows']
                rec = dict(name=name, windows=len(windows))
                if truth is not None:
                    d = delivery(row['raw'])
                    fixed = d.bpm_x100/100 or None
                    result = assess(windows, truth, row['n']/48, fixed)
                    stable = reference_type(truth) == 'stable'
                    rec.update(result=result, absent=fixed is None, stable=stable,
                               protected=stable and name != 'live' and
                               baseline_pass(d, truth, row['n']/48))
                scores.append(rec)
    require(len(scores) == 72 and sum('result' in r for r in scores) == 53 and
            sum(r.get('protected', False) for r in scores) == 9, 'coverage')
    return scores


def baseline_pass(d, truth, duration):
    return timing([b[0] for b in d.beats], truth, duration)['passed']


def report(scores):
    supported = [r for r in scores if 'result' in r]
    absent = [r for r in supported if r['name'] == 'live' and r['absent']]
    require(len(absent) == 30, 'live denominator')
    for name, group in [('live', [r for r in supported if r['name'] == 'live']),
                        ('absent', absent),
                        ('controls', [r for r in supported if r['name'] != 'live']),
                        ('protected', [r for r in supported if r['protected']])]:
        print(name, len(group), sum(r['windows'] for r in group))
        for key in ('fixed', 'raw', 'path', 'top3'):
            results = [r['result'][key] for r in group]
            totals = [sum((Counter(m[field]) for m in results), Counter())
                      for field in ('counts', 'changes')]
            print(key, sum(m['passed'] for m in results), max(m['longest'] for m in results),
                  *map(dict, totals))
    lost = sum(r['result']['raw']['passed'] and not r['result']['path']['passed']
               for r in supported)
    kept = sum(r['protected'] and r['result']['path']['passed'] for r in supported)
    hits = sum(r['result']['path']['passed'] for r in absent)
    print('lost, kept, hits', lost, kept, hits)
    return not lost and kept == 9 and hits >= 24


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = score(args.base, args.capture, args.digest)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print('development pass', report(records))
