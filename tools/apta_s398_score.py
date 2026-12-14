# SPDX-License-Identifier: Apache-2.0
"""Reference-assisted rank ceilings for two distinct development sets."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import read, require, verify
from apta_s341_audit import delivery
from apta_s375_score import references
from apta_s386_capture import bound, packages
from apta_s386_score import grade, reference
from apta_s396_score import region
from apta_s397_score import label
from apta_s398_capture import rank


def assess(p, band, classify):
    rates = p['rates']
    require(rank(p['windows']) == rates, 'rank replay')
    first = classify(rates[0]) if rates else 'absent'
    if band == 'unknown':
        hit = 'unknown'
    else:
        hit = next((str(i) for i, v in enumerate(rates, 1) if classify(v) == 'correct'), None)
        if not hit:
            seen = any(classify(v) == 'correct' for w in p['windows'] for v in w if v)
            hit = 'unranked' if seen else 'unseen'
    return dict(band=band, prior=bool(delivery(p['raw']).bpm_x100), first=first, hit=hit)


def score(base, data):
    verify(base)
    folder = base/'s386-20261214'
    old = json.loads(bound(folder/'capture.json',
                     '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    dance, full = [], []
    for p, r, (digest, z, names) in zip(data[0], old, packages(folder), strict=True):
        require(digest == r['source'] and p['pcm'] == r['pcm'], 'S386 binding')
        _, points = reference(z.read(names[1]), names[0], r['n']/48)
        dance.append(assess(p, region(points), lambda v: grade(v, points)))
    original = read(base/'s356-20261213/scored.json')
    for p, (r, truth), s in zip(data[1], references(base, 'full'), original, strict=True):
        require(p['pcm'] == r['pcm'] and p['raw'] == r['raw'], 'S356 binding')
        target = round(s['tempo']*100)
        band = region([(0, 6000000/target, 4)])
        full.append(assess(p, band, lambda v: label(v, target, truth, r['n']/48)))
    require(len(data) == 2 and [sum(r['prior'] for r in rows) for rows in (dance, full)]
            == [12, 61], 'bypass')
    return dance, full


def report(rows):
    missing = [r for r in rows if not r['prior']]
    for name, subset in [('all', rows), ('prior', [r for r in rows if r['prior']]),
                         ('missing', missing)] + [(b, [r for r in missing if r['band'] == b])
                                                  for b in ('inside', 'edge', 'outside', 'unknown')]:
        print(name, len(subset), Counter(r['hit'] for r in subset),
              Counter(r['first'] for r in subset))


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), data)
    for cohort in results:
        report(cohort)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
