# SPDX-License-Identifier: Apache-2.0
"""Freeze distinct weighted peaks before grading the S451 development set."""
from collections import Counter, defaultdict
from itertools import groupby, islice
import json
import math
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s452_score import TRACE, evaluate, paired, targets

PAIRS = '57cf908d65c53873f6b61b83cabfb8a061f9c89a2bb2a7f89934c6116b60968d'
REPORT = '0e1209031bc2610cf815c48bea228dcb9e93b012bb570543bf3db67123dd16c6'


def select(scores):
    require(all(math.isfinite(v) for v in scores), 'nonfinite score')
    runs = [(value, next(items)[0]) for value, items in
            groupby(enumerate(scores, 19), key=lambda pair: pair[1])]
    peaks = sorted((-value, lag) for i, (value, lag) in enumerate(runs)
                   if value > 0 and (not i or value > runs[i-1][0])
                   and (i+1 == len(runs) or value > runs[i+1][0]))
    kept = []
    for _, lag in peaks:
        if all(39 * max(lag, k) > 41 * min(lag, k) for k in kept):
            kept.append(lag)
            if len(kept) == 3:
                break
    return dict(kept=kept, peaks=[k for _, k in peaks])


def capture(base):
    traces = json.loads(bound(base/'s451-20261220/retry/trace.json', TRACE))
    require(len(traces) == 756, 'trace count')
    result = []
    for trace in traces:
        lines = trace['lines']
        pairs = [(int(k), float(v)) for s in lines if s.startswith('strength ')
                 for _, k, v in [s.split()]]
        require([k for k, _ in pairs] == list(range(19, 141)) or
                (not pairs and lines[-1] in ('stop short', 'stop silence')), 'lag order')
        item = select([v for _, v in pairs])
        winner = [int(s.split()[1]) for s in lines if s.startswith('lag ')]
        require((winner if pairs else [0]) == (item['kept'][:1] or [0]), 'S341 maximum')
        result.append(dict(group=trace['group'], pcm=trace['pcm'], **item))
    return result


def grade(item, winners, target):
    def hit(k):
        return abs(target/(5625/k)-1) <= .025

    prev = paired(winners, target)
    kept = item['kept']
    require((kept[:1] or [0]) == winners[:1], 'S452 maximum')
    rank = next((i for i, k in enumerate(kept, 1) if hit(k)), 0)
    return Counter({f'rank_{rank}' if rank else 'miss': 1},
                   count=1, full=int(len(kept) == 3), unavailable=int(not kept),
                   covered=int(bool(rank)), any_peak=int(any(map(hit, item['peaks']))),
                   original=prev['weighted'], lost=int(prev['weighted'] and not rank),
                   double_miss=prev['miss'], double_recovered=int(prev['miss'] and bool(rank)))


def passes(groups):
    c = groups['clips_3']
    return (not any(g['lost'] for g in groups.values()) and
            2*(c['covered']-c['original']) > c['count']-c['original'] and
            2*c['double_recovered'] > c['double_miss'])


def score(base, labels, items):
    rows = json.loads(bound(base/'s452-20261220/retry/paired.json', PAIRS))
    prior = evaluate(base, labels, rows)
    require(sha((json.dumps(prior, sort_keys=True, indent=2)+'\n').encode()) == REPORT,
            'S452 parity')
    groups = defaultdict(Counter)
    excluded = Counter()
    for item, row, (group, pcm, key, target) in zip(
            items, rows[:756], islice(targets(base, labels), 756), strict=True):
        require(item['pcm'] == pcm and item['group'] == group, 'input order')
        if key in prior['excluded']:
            excluded[key] += 1
        else:
            groups[key].update(grade(item, row['winners'], target))
    require(excluded == prior['excluded'] and len(groups) == 4, 'inventory')
    for key, counts in groups.items():
        prev = prior['groups'][key]
        require((counts['count'], counts['original'], counts['double_miss']) ==
                (prev['count'], prev['weighted'], prev['miss']), 'baseline')
    return dict(groups=groups, excluded=excluded, decision='advance' if passes(groups) else 'stop')


if __name__ == '__main__':
    base, out = map(Path, sys.argv[1:3])
    if len(sys.argv) == 3:
        result = capture(base)
    else:
        labels, path, digest = sys.argv[3:]
        result = score(base, Path(labels), json.loads(bound(Path(path), digest)))
    with out.open('x') as f:
        json.dump(result, f, sort_keys=True, indent=2, allow_nan=False)
        f.write('\n')
