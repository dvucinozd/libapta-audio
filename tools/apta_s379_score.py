# SPDX-License-Identifier: Apache-2.0
"""Score frozen model event rates. Never use annotations to fit model rates."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from apta_rekordbox_grid import read_reference
from apta_s341 import local, require, sha, verify
from apta_s341_audit import delivery
from apta_s366_capture import cohort
from apta_s370_phase import frozen
from apta_s378_flanks import frozen as proposals
from apta_s379_capture import selection


def rate(events, duration):
    x = np.asarray(events)
    require(np.all(np.isfinite(x)) and np.all(np.diff(x) > 0), 'invalid events')
    rates = []
    for q in range(4):
        t = x[(x >= duration*q/4) & (x < duration*(q+1)/4)]
        if len(t) < 6 or t[-1]-t[0] < duration/8:
            return None
        rates.append(60/np.polyfit(np.arange(len(t)), t, 1)[0])
    bpm = float(np.median(rates))
    return bpm if all(abs(v-bpm) <= .02*bpm for v in rates) else None


def verdict(rates, apta, dat):
    if any(v is None for v in rates):
        return 'unsupported'
    a, b = [all(abs(v-ref) <= .01*ref for v in rates) for ref in (apta, dat)]
    return ('both' if b else 'APTA') if a else ('DAT' if b else 'neither or split')


def score(base, folder, digest):
    verify(base)
    cases = frozen(folder, digest, 11)
    controls = frozen(base/'s366-20261214',
                      'f9db6864ccd36c21a66b39de1b6d174b49a3b30962ca7c34ef81e58947d2c0e4', 17)
    fills = {r['pcm']: r['median'] for r in proposals(base)['full'] if r.get('status') == 'fill'}
    entries = selection(base)+cohort(base)
    require(len({r['pcm'] for _, _, r in entries}) == 28, 'duplicate')
    rows = []
    for (_, item, row), cap in zip(entries, cases+controls, strict=True):
        require(row['pcm'] == cap['pcm'], 'wrong PCM')
        rates = [rate(cap[k][0], row['n']/48000) for k in ('beat_this', 'madmom')]
        data = local(item['dat']).read_bytes()
        require(sha(data) == row['dat'], 'reference changed')
        ref = read_reference(data, row['n'], 48000)
        require(ref.supported, 'unsupported DAT')
        dat = ref.bpm_x100/100
        d = delivery(row['raw'])
        apta = d.bpm_x100/100 or fills[row['pcm']]
        group = ('grid' if d.beats else 'fill' if not d.bpm_x100 else
                 'bpm match' if abs(apta-dat) <= .01*dat else 'bpm dispute')
        rows.append(dict(group=group, rates=rates, apta=apta, dat=dat,
                         result=verdict(rates, apta, dat)))
    require(Counter(r['group'] for r in rows) ==
            {'grid': 17, 'fill': 2, 'bpm match': 6, 'bpm dispute': 3}, 'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('digest')
    args = parser.parse_args()
    rows = score(args.base, Path('.'), args.digest)
    with Path('scores.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(Counter((r['group'], r['result']) for r in rows))
