# SPDX-License-Identifier: Apache-2.0
"""Paired midpoint and integrated phase residuals on frozen S460 paths."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s460_local import distance, summary, supported

CAPTURE = '1916016cd76271ce9b273bd79a077cb53a591c88d9561e8af231fe60bfc993af'
REPORT = 'f950f84dd706fa2ecec1d280b64a2e576da4560546401cab2c868d7a72cb3e3e'


def residual(rows, first):
    a, b = rows[0]['local'], rows[-1]['local']
    start = 6+3*first
    end = start+3*(len(rows)-1)
    rates = [r['path'] for r in rows]
    require(a['rate'] == rates[0] and b['rate'] == rates[-1] and
            all(40 <= r <= 300 for r in rates), 'path geometry')
    observed = (end*b['rate']-start*a['rate'])/60 + a['phase']-b['phase']
    predicted = sum((x+y)*3/120 for x, y in zip(rates, rates[1:]))
    cycles = abs((observed-predicted+.5) % 1-.5)
    period = 30000*(1/a['rate']+1/b['rate'])
    baseline = distance(a, b, (start+end)/2)
    if len(rows) == 2:
        require(abs(baseline-cycles*period) < 1e-8, 'adjacent equivalence')
    return dict(mid=baseline, integrated=cycles*period, period=period,
                ambiguous=a['ambiguous'] or b['ambiguous'],
                strong=all(supported(r['local']) for r in rows))


def pairs(windows, step):
    counts, records = Counter(), []
    for i in range(len(windows)-step):
        section = windows[i:i+step+1]
        if not (supported(section[0]['local']) and supported(section[-1]['local'])):
            counts['unsupported_endpoint'] += 1
        elif any(r['path'] is None for r in section):
            counts['missing_inside'] += 1
        else:
            records.append(residual(section, i))
    require(sum(counts.values())+len(records) == len(windows)-step, 'pairs')
    return counts, records


def metrics(records):
    out = dict(pairs=len(records), gains=0, losses=0)
    for r in records:
        out['gains'] += int(r['integrated'] <= 50 < r['mid'])
        out['losses'] += int(r['mid'] <= 50 < r['integrated'])
    for k in ('mid', 'integrated'):
        out[k] = dict(within50=sum(r[k] <= 50 for r in records),
                      half=sum(r[k]/r['period'] >= .4 for r in records),
                      median_ms=round(median(r[k] for r in records), 3) if records else None)
    return out


def evaluate(rows):
    prev = json.dumps(summary(rows), sort_keys=True, indent=2, allow_nan=False)+'\n'
    require(sha(prev.encode()) == REPORT, 'S460 parity')
    result = {}
    for group in ('supplied', 'control'):
        counts, records = Counter(), []
        for row in rows:
            if row['group'] != group:
                continue
            _, adjacent = pairs(row['windows'], 1)
            counts['adjacent_checks'] += len(adjacent)
            excluded, track = pairs(row['windows'], 4)
            counts.update(excluded)
            m = metrics(track)
            counts['tracks_net_loss'] += int(m['losses'] > m['gains'])
            records.extend(track)
        result[group] = dict(counts=counts, all_pairs=metrics(records),
                             clear=metrics([r for r in records if not r['ambiguous']]),
                             ambiguous=metrics([r for r in records if r['ambiguous']]),
                             strong_throughout=metrics([r for r in records if r['strong']]))
    result['decision'] = decision(result)
    return result


def decision(result):
    s = result['supplied']['all_pairs']
    return 'investigate' if (s['gains'] > s['losses'] and
                             not result['supplied']['counts']['tracks_net_loss'] and
                             not result['control']['all_pairs']['losses']) else 'close'


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[1]), CAPTURE))
    with Path(sys.argv[2]).open('x') as out:
        json.dump(evaluate(data), out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
