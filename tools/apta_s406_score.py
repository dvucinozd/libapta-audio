# SPDX-License-Identifier: Apache-2.0
"""Reference-assisted access bounds and observed shadow matches."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from apta_s341 import require, verify
from apta_s386_capture import bound
from apta_s386_score import reference
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s405_score import clocks
from apta_s406_capture import peaks, previous


def bounds(n, lag):
    center = np.float32(4*n)/np.float32(lag)
    return [max(1, int(np.ceil(center*np.float32(.975)))), int(center*np.float32(1.025))]


def reachable(n, lag, bpm):
    first, last = bounds(n, lag)
    target = bpm*4*n/5625
    return first <= last and first-.5 <= 1.01*target and last+.5 >= .99*target


def assess(p, n, bpm):
    raw, weighted = peaks(p['raw']), peaks(p['weighted'])
    require([s[0] for s in p['scans']] == weighted[:3], 'order')
    for lag, lo, hi, best, tempo in p['scans']:
        require([lo, hi] == bounds(n, lag) and
                ((lo <= best <= hi and tempo > 0) or best == tempo == 0), 'bounds')
    if bpm is None:
        return {}

    def rank(lags):
        return next((i for i, lag in enumerate(lags, 1) if reachable(n, lag, bpm)), 0)

    hit = next((i for i, s in enumerate(p['scans'], 1)
                if abs(s[-1]-1000*bpm) <= 10*bpm), 0)
    return dict(raw=rank(raw), weighted=rank(weighted), hit=hit,
                shifted=raw[0] != weighted[0])


def score(base, data):
    verify(base)
    prior = json.loads(bound(base/'s405-20261214/scores.json',
                       '5aa706f6ba04b8e4cf70d2b2eeb57a93c7ef3a288bcbabda07f816c971daf2e5'))['prior']
    refs = ((p, name, ref) for p, name, ref in clocks(base, original(base))
            if decision(p)[0] == 'prior')
    rows = []
    for p, old, r, (item, name, ref) in zip(data, previous(base), prior, refs, strict=True):
        require(p['pcm'] == old['pcm'] == item['pcm'] and name == r['source'], 'pairing')
        if name == 'DAT':
            bpm = ref/100
        else:
            status, pts = reference(*ref, old['n']/48)
            require(status in ('stable', 'variable'), 'chart')
            bpm = 60000/pts[0][1] if pts else None
        require((bpm is None) == (r['label'] == 'unknown'), 'support')
        label = r['label'] if r['label'] in ('correct', 'unknown') else 'disputed'
        rows.append(dict(kind='grid' if r['branch'] == 'grid' else 'tempo', label=label,
                         dual=r.get('evidence') == 'reference',
                         **assess(p, old['n']//512+1, bpm)))
    return rows


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), data)
    for kind in ('tempo', 'grid'):
        for label in ('correct', 'disputed', 'unknown'):
            group = [r for r in results if r['kind'] == kind and r['label'] == label]
            print(kind, label, len(group), Counter((r.get('raw'), r.get('weighted'),
                  r.get('hit'), r['dual']) for r in group))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
