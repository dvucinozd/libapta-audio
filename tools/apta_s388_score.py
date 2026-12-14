# SPDX-License-Identifier: Apache-2.0
"""Paired audit of S388 suppression. Never replace a rate or fill a gap."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_s341 import require
from apta_s386_capture import bound
from apta_s387_score import evaluate
from apta_s388_capture import baseline


def apply(p, result):
    require(p['pcm'] == result['pcm'], 'pair mismatch')
    require(result.get('raw') == p.get('raw'), 'changed delivery')
    if p['reason'] == 'bypass' or not p['paired']:
        require(not result['veto'] and 'quarters' not in result, 'invalid veto')
    else:
        require(len(result['quarters']) == 4 and result['veto'] == (result['opposite'] >= 3),
                'incomplete vote')
    require(result['paired'] == (0 if result['veto'] else p['paired']), 'changed tempo')
    return dict(p, paired=result['paired'])


def audit(folder, records):
    old = baseline(folder)
    original = json.loads(bound(folder/'scores.json',
                                'afc7bd15df6e4832dfa5ed13aedac63e76a0b61b37aaba981a79e01a40dae4b3'))
    require(evaluate(folder, old) == original, 'S387 replay')
    updated = [apply(p, r) for p, r in zip(old, records, strict=True)]
    new = evaluate(folder, updated)
    return [dict(group=a['group'], matched=a['matched'], prior=a['before'],
                 before=a['after'], after=b['after'], opposite=r.get('opposite'))
            for a, b, r in zip(original, new, records, strict=True)]


def gate(rows):
    proposals = [r for r in rows if r['prior'] == 'absent' and r['matched']]
    require(Counter(r['before'] for r in proposals) ==
            Counter(correct=13, half=1, double=1, absent=6), 'control coverage')
    return all(r['after'] == ('absent' if r['prior'] == 'absent' and
                              r['before'] in ('half', 'double') else r['before']) for r in rows)


def report(rows):
    for group in ('slow', 'fast', 'excluded'):
        part = [r for r in rows if (r['group'] if r['matched'] else 'excluded') == group
                and r['prior'] == 'absent']
        print(group, Counter((r['before'], r['after']) for r in part))
    print('opposite quarters', Counter((r['before'], r['opposite']) for r in rows
                                       if r['matched'] and r['opposite'] is not None))
    print('development pass', gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    scores = audit(args.folder, json.loads(bound(args.capture, args.digest)))
    with args.output.open('x') as out:
        json.dump(scores, out, allow_nan=False)
    report(scores)
