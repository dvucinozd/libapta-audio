# SPDX-License-Identifier: Apache-2.0
"""Freeze two beat-count predictions, then score against S373 events."""
from bisect import bisect_right
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s375_score import references
from apta_s386_capture import bound

PATHS = '463f06d3b8df2392fcfd886ef85818e82218c09cf4d5e994593fc8f74b7f45d3'


def predict(rates):
    require(len(rates) == 5, 'five centres')
    if None in rates:
        return None
    require(all(40 <= r <= 300 for r in rates), 'rate')
    return [(rates[0]+rates[-1])/10, sum(a+b for a, b in zip(rates, rates[1:]))/40]


def freeze(base):
    rows = json.loads(bound(base/'s380-20261214/capture.json', PATHS))['live']
    require(len(rows) == len({r['pcm'] for r in rows}) == 34, 'population')
    out = []
    for row in rows:
        rates = [x['path'] for x in row['native']]
        out.append(dict(pcm=row['pcm'], pairs=[predict(rates[i:i+5]) for i in range(len(rates)-4)]))
    return out


def advance(t, start):
    end = start+12000
    if start < t[0] or end > t[-1]:
        return None
    a = bisect_right(t, start)-1
    b = bisect_right(t, end)-1
    if any(t[i+1]-t[i] > 1500 for i in range(a, b+int(t[b] < end))):
        return None

    def phase(i, x):
        return i if t[i] == x else i+(x-t[i])/(t[i+1]-t[i])
    return phase(b, end)-phase(a, start)


def metrics(errors):
    result = dict(count=len(errors), gains=sum(x >= .5 > y for x, y in errors),
                  losses=sum(y >= .5 > x for x, y in errors))
    for i, key in enumerate(('baseline', 'integral')):
        values = [e[i] for e in errors]
        result[key] = dict(median=median(values) if values else None,
                           large=sum(x >= .5 for x in values))
    return result


def verdict(tracks, overall):
    return 'investigate' if (tracks['eligible'] == 34 and tracks['better'] > 17
                             and overall['gains'] >= overall['losses']) else 'close'


def score(base, rows):
    counts, tracks = Counter(), Counter()
    near, far, private = [], [], []
    for item, (r, times) in zip(rows, references(base, 'live'), strict=True):
        require(item['pcm'] == r['pcm'] and len(item['pairs']) == (r['n']-576000)//144000-3,
                'geometry')
        require(times and times == sorted(set(times)), 'beat order')
        errors = []
        for i, prediction in enumerate(item['pairs']):
            counts['total'] += 1
            if prediction is None:
                counts['missing'] += 1
                continue
            truth = advance(times, 6000+3000*i)
            if truth is None:
                counts['unsupported'] += 1
                continue
            x, y = prediction
            pair = abs(x-truth), abs(y-truth)
            errors.append(pair)
            (near if pair[0] <= .02*truth else far).append(pair)
        m = metrics(errors)
        private.append(m)
        if errors:
            tracks['eligible'] += 1
            diff = m['baseline']['median']-m['integral']['median']
            tracks['better' if diff > 1e-9 else 'worse' if diff < -1e-9 else 'tie'] += 1
    overall = metrics(near+far)
    require(len(private) == 34 and counts['total'] == overall['count']+
            counts['missing']+counts['unsupported'], 'accounting')
    return dict(tracks=tracks, coverage=counts, overall=overall, near=metrics(near),
                far=metrics(far), decision=verdict(tracks, overall)), private


if __name__ == '__main__':
    root, path = map(Path, sys.argv[1:3])
    if len(sys.argv) == 3:
        result = freeze(root)
    else:
        data = json.loads(bound(Path('predictions.json'), sys.argv[3]))
        require(data == freeze(root), 'predictions')
        result, details = score(root, data)
        with path.with_suffix('.private.json').open('x') as out:
            json.dump(details, out, sort_keys=True, allow_nan=False)
    with path.open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
