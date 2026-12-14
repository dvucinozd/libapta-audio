# SPDX-License-Identifier: Apache-2.0
"""Audio-derived local change checks on frozen S399 decisions."""
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s399_consensus import inputs, route


def near(value, rate):
    return rate > 0 and abs(value-rate)*100 <= rate


def inspect(windows, rate):
    run = longest = 0
    flags = []
    for w in windows:
        contrary = bool(rate and near(w[1], w[0]) and not any(near(x, rate) for x in w))
        flags.append(contrary)
        run = run+1 if contrary else 0
        longest = max(longest, run)
    return dict(rate=rate, flags=flags, longest=longest, veto=longest >= 2)


def records(base):
    data = inputs(base/'s398-20261214')
    prior = json.loads(bound(base/'s399-20261214/capture.json',
                       'c43e32e027dee0d6947c3610a3995a3a7502d232575cdaa314bde607ae51e683'))
    require([[route(p) for p in group] for group in data] == prior, 'S399 decisions')
    return data, prior


def check(p, old):
    if 'raw' in old:
        return old
    rate = old['bpm'] or next(iter(p['rates']), 0)
    info = inspect(p['windows'], rate)
    return dict(pcm=p['pcm'], bpm=0 if info['veto'] else old['bpm'], **info)


if __name__ == '__main__':
    data, prior = records(Path(sys.argv[1]))
    rows = [[check(p, old) for p, old in zip(group, votes, strict=True)]
            for group, votes in zip(data, prior, strict=True)]
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(rows, stream, allow_nan=False)
    print(sha(out.read_bytes()))
