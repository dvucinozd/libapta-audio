# SPDX-License-Identifier: Apache-2.0
"""Freeze directed rival contrasts before opening S425 grades."""
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s404_quiet import original
from apta_s425_select import freeze


def evidence(windows, rates, v, first, scans):
    def near(x):
        return 100*abs(x-v) <= v

    n = len(windows)
    result = dict(path=sum(near(w[0]) for w in windows)/n,
                  peak=sum(near(w[1]) for w in windows)/n,
                  any_peak=sum(any(map(near, w[1:])) for w in windows)/n,
                  rank=-rates.index(v),
                  first=int(near(first/10)))
    if scans is not None:
        result['native'] = int(any(near(x/10) for x in scans))
    return result


def pairs(row, windows, scans):
    chosen = row['choice']
    values = {v: evidence(windows, row['rates'], v, row['first'], scans)
              for v in row['rates']}
    return [dict(rate=v, gaps={k: x-values[chosen][k] for k, x in fields.items()})
            for v, fields in values.items() if v != chosen]


def choices(base):
    rows = json.loads(bound(base/'s425-20261216/choices.json',
                      '7c650cc2c114754a52c3478ae9a3900f3b034aaaa15b223eb4d4e140dd4c1453'))
    require(rows == freeze(base), 'S425 replay')
    return rows


def capture(base):
    rows = choices(base)
    groups = original(base)
    traces = json.loads(bound(base/'s421-20261215/capture.json',
                        '10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98'))
    native = {}
    for p, t in zip(groups[1], traces, strict=True):
        require(p['pcm'] == t['pcm'], 'S421 pairing')
        native[p['pcm']] = [c['tempo'] for c in t['candidates']]
    result = []
    for r, p in zip(rows, sum(groups, []), strict=True):
        require(r['pcm'] == p['pcm'], 'window pairing')
        if not r.get('choice'):
            continue
        scans = native.get(p['pcm'])
        if scans is not None:
            require(1 <= len(scans) <= 3 and scans[0] == r['first'], 'scans')
        result.append(dict(pcm=p['pcm'], chosen=r['choice'], scans=scans,
                           rivals=pairs(r, p['windows'], scans)))
    require(len(result) == 94, 'all S425 votes')
    return result


if __name__ == '__main__':
    data = capture(Path(sys.argv[1]))
    path = Path('pairs.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
