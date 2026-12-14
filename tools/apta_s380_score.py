# SPDX-License-Identifier: Apache-2.0
"""Paired scoring of the frozen S374 and Rust-envelope captures."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s374_score import assess
from apta_s374_tempo import HASHES
from apta_s375_score import references


def score(base, path, digest):
    verify(base)
    data = path.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    groups = json.loads(data)
    scores = []
    for name in (*HASHES, 'full'):
        pairs = ((r, t) for r, t in references(base, name)
                 if name != 'full' or not delivery(r['raw']).bpm_x100)
        for (r, truth), cap in zip(pairs, groups[name], strict=True):
            require(r['pcm'] == cap['pcm'], 'wrong track')
            row = dict(name=name, absent=not delivery(r['raw']).bpm_x100)
            if truth is not None:
                for key in ('original', 'native'):
                    row[key] = assess(cap[key], truth, r['n']/48, None)
            scores.append(row)
    require(len(scores) == 130 and sum('native' in r for r in scores) == 111,
            'reference coverage')
    return scores


def summarize(rows, metric):
    def ok(r, key):
        return r[key][metric]['passed']
    totals = [sum((Counter(r[k][metric]['counts']) for r in rows), Counter())
              for k in ('original', 'native')]
    lost = sum(ok(r, 'original') and not ok(r, 'native') for r in rows)
    gained = sum(ok(r, 'native') and not ok(r, 'original') for r in rows)
    return dict(passes=[sum(ok(r, k) for r in rows) for k in ('original', 'native')],
                lost=lost, gained=gained, correct=[t['ok'] for t in totals],
                missing=[t['missing'] for t in totals])


def report(scores):
    passed = True
    for name in (*HASHES, 'full'):
        rows = [r for r in scores if r['name'] == name and 'native' in r]
        path = summarize(rows, 'path')
        print(name, len(rows), 'path', path, 'peaks', summarize(rows, 'top3'))
        passed &= not path['lost'] and path['correct'][1] >= path['correct'][0]
    print('path screen', passed)
    return passed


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
    report(records)
