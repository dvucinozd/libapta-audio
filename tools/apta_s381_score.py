# SPDX-License-Identifier: Apache-2.0
"""Paired final BPM audit on frozen Rust decisions."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s374_tempo import HASHES
from apta_s375_score import references, scaled


def grade(bpm, target, truth, duration):
    if not bpm:
        return 'absent'
    if truth is None:
        return 'unknown'
    if target is not None:
        return 'correct' if abs(bpm-target)*100 <= target else 'wrong'
    slope = np.polyfit(np.arange(len(truth)), truth, 1)[0]
    ref = 6000000/slope
    n = int((duration-12000)//3000)+1
    ok = abs(bpm-ref) <= .01*ref and scaled([bpm/100]*n, 1, truth, duration)['passed']
    return 'correct' if ok else 'wrong'


def evaluate(base, capture, digest):
    verify(base)
    data = capture.read_bytes()
    require(sha(data) == digest, 'changed predictions')
    predictions = iter(json.loads(data))
    original = read(base/'s356-20261213/scored.json')
    rows = []
    for name in (*HASHES, 'full'):
        for i, (r, truth) in enumerate(references(base, name)):
            p = next(predictions)
            require(p['pcm'] == r['pcm'] and p['name'] == name, 'pair mismatch')
            bpm = delivery(r['raw']).bpm_x100
            target = round(original[i]['tempo']*100) if name == 'full' else None
            if bpm:
                require(p['reason'] == 'bypass' and p['raw'] == r['raw'], 'changed output')
            else:
                require(p['reason'] != 'bypass', 'wrong bypass')
            result = dict(name=name, reason=p['reason'])
            for key, value in [('before', bpm), ('median', bpm or p['median']),
                               ('after', bpm or p['bpm'])]:
                result[key] = grade(value, target, truth, r['n']/48)
            rows.append(result)
    require(next(predictions, None) is None and len(rows) == 191 and
            sum(r['reason'] == 'bypass' for r in rows) == 92, 'coverage')
    return rows


def gate(rows):
    proposals = [r for r in rows if r['reason'] == 'accepted']
    return (any(r['name'] == 'full' for r in proposals) and
            all(r['after'] == 'correct' for r in proposals) and
            all(r['after'] == r['before'] for r in rows if r['reason'] == 'bypass'))


def report(rows):
    for name in (*HASHES, 'full'):
        group = [r for r in rows if r['name'] == name]
        print(name, Counter(r['reason'] for r in group))
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in group if r['reason'] != 'bypass' or name == 'full'))
        print('new', Counter((r['median'], r['after']) for r in group if r['reason'] == 'accepted'))
    print('development pass', gate(rows))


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
    report(rows)
