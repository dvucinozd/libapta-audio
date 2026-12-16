# SPDX-License-Identifier: Apache-2.0
"""Bound doubled-clock access from frozen scan geometry, without clocks from labels."""
from itertools import product
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s403_capture import paired
from apta_s404_quiet import original
from apta_s406_score import bounds, reachable
from apta_s427_capture import select


def previous(base):
    return json.loads(bound(base/'s427-20261216/capture.json',
                      '6504655f76767b39cde4946aae315e6efdbe621b6e8bb00f51a7dc936c652761'))


def compatible(n, width, rate):
    # Compare integer endpoints in half-bin and half-millibpm units.
    lags = []
    for lag in range(19, 141):
        lo, hi = bounds(n, lag)
        if max(0, hi-lo+1) != width:
            continue
        if not rate or (width and (2*lo-1)*5625000 <= (2*rate+1)*4*n
                        and (2*hi+1)*5625000 >= (2*rate-1)*4*n):
            lags.append(lag)
    require(lags, 'inconsistent scan')
    return lags


def first(flags):
    return next((i for i, flag in enumerate(flags, 1) if flag), 0)


def access(options):
    ranks = {first(path) for path in product(*options)}
    return ranks.pop() if len(ranks) == 1 else None


def measure(row, windows, frames, known):
    target = row['value']*2

    def near(x):
        return 100*abs(x-target) <= target

    rank = first(map(near, row['rates']))
    if not rank:
        return None
    n = frames//512+1
    options, sizes = [], []
    for i, (width, rate) in enumerate(zip(row['bins'], row['scans'], strict=True)):
        lags = compatible(n, width, rate)
        sizes.append(len(lags))
        if known is not None:
            require(known[i]['lag'] in lags and rate == known[i]['tempo'], 'known lag')
            lags = [known[i]['lag']]
        options.append({reachable(n, lag, target/100) for lag in lags})
    hit = first(abs(x-10*target)*100 <= 10*target for x in row['scans'])
    return dict(pcm=row['pcm'], target=target, local=row['rates'][rank-1],
                rank=rank, access=access(options), hit=hit, sizes=sizes,
                path=sum(near(w[0]) for w in windows)/len(windows),
                peak=sum(near(w[1]) for w in windows)/len(windows),
                any_peak=sum(any(map(near, w[1:])) for w in windows)/len(windows))


def capture(base):
    groups = original(base)
    dance = json.loads(bound(base/'s386-20261214/capture.json',
                       '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    traces = json.loads(bound(base/'s421-20261215/capture.json',
                        '10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98'))
    geometry = [dance, traces, groups[2], *paired(base)]
    data = []
    for row, p, source in zip(previous(base), sum(groups, []), sum(geometry, []), strict=True):
        require(row['pcm'] == p['pcm'] == source['pcm'], 'identity')
        if not 0 < row.get('value', 0) <= 10000:
            continue
        require(select(row['rates'], row['scans'])['value'] == row['value'], 'vote')
        known = source['candidates'] if 'lines' in source and 'candidates' in source else None
        result = measure(row, p['windows'], source['n'], known)
        if result:
            data.append(result)
    require(len(data) == len({r['pcm'] for r in data}) == 21, 'population')
    return data


if __name__ == '__main__':
    data = capture(Path(sys.argv[1]))
    path = Path('double.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
