# SPDX-License-Identifier: Apache-2.0
"""Paired local tempo scores for the S377 gap filling screen."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s374_tempo import HASHES
from apta_s375_score import references, scaled
from apta_s377_stability import previous, decide


def evaluate(base, capture, digest):
    verify(base)
    data = capture.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    groups = json.loads(data)
    old = previous(base)
    scores = []
    for name in (*HASHES, 'full'):
        for (r, truth), p, prev in zip(references(base, name), groups[name], old[name], strict=True):
            require(r['pcm'] == p['pcm'] == prev['pcm'], 'wrong track')
            if delivery(r['raw']).bpm_x100:
                require(p == prev == dict(pcm=r['pcm'], raw=r['raw']), 'changed bypass')
                scores.append(dict(name=name, status='bypass'))
                continue
            path = prev['paths']
            duration = r['n']/48
            require(len(p['votes']) in (0, 4), 'invalid votes')
            replay = decide(path, duration, lambda _: p['votes'])
            require(p == dict(pcm=r['pcm'], **replay), 'invalid decision')
            result = dict(name=name, status=p['status'], known=truth is not None,
                          votes=sum(p['votes']), checked=bool(p['votes']),
                          gaps=path.count(None))
            if truth is not None:
                for key, values in [('path', path), ('median', [p['median']]*len(path)),
                                    ('candidate', p['out'])]:
                    result[key] = scaled(values, 1, truth, duration)
            scores.append(result)
    require(len(scores) == 191 and sum(r['status'] == 'bypass' for r in scores) == 92
            and sum(r.get('known', False) for r in scores) == 92, 'coverage')
    return scores


def verdict(rows):
    known = [r for r in rows if r.get('known')]
    gained = sum(r['name'] == 'full' and r['candidate']['passed'] and
                 not r['path']['passed'] for r in known)
    failed = sum(r['status'] == 'fill' and not r['candidate']['passed'] for r in known)
    unknown = sum(r['status'] == 'fill' and not r['known'] for r in rows)
    lost = sum(r['path']['passed'] and not r['candidate']['passed'] for r in known)
    live = sum(r['name'] == 'live' and r['candidate']['passed'] for r in known)
    return dict(gained=gained, failed_fills=failed, unknown_fills=unknown, lost=lost,
                live=live, passed=gained >= 1 and not (failed or unknown or lost) and live >= 28)


def report(rows):
    for name in (*HASHES, 'full'):
        active = [r for r in rows if r['name'] == name and r['status'] != 'bypass']
        valid = [r for r in active if r['known']]
        print(name, len(active), 'checked', sum(r['checked'] for r in active),
              'passes', [sum(r[k]['passed'] for r in valid)
                         for k in ('path', 'median', 'candidate')])
        print(Counter((r['status'], r['path']['passed'], r['candidate']['passed'])
                      if r['known'] else (r['status'], 'unsupported') for r in active))
        fills = [r for r in valid if r['status'] == 'fill']
        print('filled windows', sum(r['gaps'] for r in fills),
              'correct additions', sum(r['candidate']['counts'].get('ok', 0)-
                                       r['path']['counts'].get('ok', 0) for r in fills))
    print(verdict(rows))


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
