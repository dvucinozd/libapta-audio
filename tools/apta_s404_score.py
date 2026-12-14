# SPDX-License-Identifier: Apache-2.0
"""Separate proposal loss from local veto on paired controls."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s404_quiet import original


def compare(before, after):
    require(before['state'] == 'proposal' and before['fixed'] == before['routed'],
            'baseline')
    return dict(quiet=after['quiet'], old_quiet=before['quiet'], state=after['state'],
                same=after['state'] == 'proposal' and before['rate'] == after['rate'],
                old_flag=bool(before['fixed']), fixed=bool(after['fixed']),
                routed=None if after['routed'] is None else bool(after['routed']))


def score(base, data):
    grades = json.loads(bound(base/'s403-20261214/scores.json',
                        '1e9df48b4d5b266c7ddaa9f9b2977426e4fceb722a464f8b240e4441a45fcfe8'))
    selected = [(p, r) for p, r in zip(sum(original(base), []), sum(grades, []), strict=True)
                if r['state'] == 'proposal']
    rows = []
    for (p, r), (a, b) in zip(selected, data, strict=True):
        require(p['pcm'] == a['pcm'] and r['rate'] == a['rate'], 'pairing')
        rows.append(dict(label=r['label'], **compare(a, b)))
    return rows


if __name__ == '__main__':
    rows = score(Path(sys.argv[1]), json.loads(bound(Path(sys.argv[2]), sys.argv[3])))
    print(Counter(tuple(r.values()) for r in rows))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(rows, out, allow_nan=False)
