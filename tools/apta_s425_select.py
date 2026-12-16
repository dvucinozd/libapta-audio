# SPDX-License-Identifier: Apache-2.0
"""Label-free shadow choice on archived local peaks."""
import json
from pathlib import Path
import sys

from apta_s341 import require, sha, verify
from apta_s398_capture import rank
from apta_s404_quiet import original
from apta_s422_capture import check
from apta_s424_capture import archived


def choose(windows, rates):
    offsets = [windows[j::4] for j in range(4)]
    winners = [v for v in rates if all(
        2*sum(abs(w[1]-v)*100 <= v for w in block) > len(block)
        for block in offsets)]
    require(len(winners) <= 1, 'overlapping candidates')
    return winners[0] if winners else 0


def freeze(base):
    verify(base)
    rows = []
    controls = list(archived(base))[:299]
    for p, old in zip(sum(original(base), []), controls, strict=True):
        require(p['pcm'] == old['pcm'], 'PCM order')
        state = check(p['raw'], old['raw'], old['lines'])
        require(state == old['state'], 'control')
        rates = rank(p['windows'])
        require(rates == p['rates'], 'rank replay')
        first = [int(s.split()[-1]) for s in old['lines'] if s.startswith('frequency false ')]
        require(len(first) <= 1, 'first rate')
        row = dict(pcm=p['pcm'], state=state, raw=old['raw'])
        if state == 'absent':
            row.update(rates=rates, first=first[0] if first else 0,
                       choice=choose(p['windows'], rates))
        rows.append(row)
    require(len({r['pcm'] for r in rows}) == len(rows) == 299, 'coverage')
    return rows


if __name__ == '__main__':
    data = freeze(Path(sys.argv[1]))
    path = Path('choices.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
