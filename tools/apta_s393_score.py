# SPDX-License-Identifier: Apache-2.0
"""Paired octave stability, independent of availability."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s389_reference import agreement
from apta_s392_range import TARGETS, validate

LEVELS = {'full', 'half'}


def level(value, rate):
    if not value:
        return 'missing'
    vote = agreement(value, rate, rate/2)
    return {'chart': 'full', 'candidate': 'half', 'neither': 'other'}[vote]


def stability(series):
    require(set(series) == set(TARGETS), 'speed coverage')
    values = set(series.values())
    if values <= LEVELS and len(values) == 1:
        return 'stable ' + series[179]
    if LEVELS <= values:
        return 'flip'
    return 'incomplete'


def evaluate(capture, manifest, refs):
    validate(manifest)
    by_pcm = {r['pcm']: r for r in capture}
    require(len(capture) == len(by_pcm) == len(manifest), 'capture coverage')
    rows = []
    for m, ref in zip(manifest, refs, strict=True):
        p = by_pcm[m['pcm']]
        require(p['n'] == m['n'] and m['target'] == ref['target'], 'alignment')
        require(ref['vote'] in ('chart', 'candidate') and
                ref['vote'] == agreement(ref['rb'], m['rate'], m['rate']/2), 'S392 vote')
        control = delivery(p['raw']).bpm_x100
        rates = dict(control=control, paired=p['paired'], joint=p['joint'],
                     bypass387=control or p['paired'], bypass390=control or p['joint'],
                     rb=ref['rb'])
        rows.append(dict(source=m['source'], target=m['target'],
                         **{k: level(v, m['rate']) for k, v in rates.items()}))
    return rows


def report(rows):
    for key in ('control', 'paired', 'joint', 'bypass387', 'bypass390', 'rb'):
        series = [{r['target']: r[key] for r in rows if r['source'] == src}
                  for src in sorted({r['source'] for r in rows})]
        print(key, Counter(r[key] for r in rows))
        print('per speed', [Counter(s[t] for s in series) for t in TARGETS])
        print('all speeds', Counter(stability(s) for s in series))
        print('179/181', Counter((s[179], s[181]) for s in series))
        pairs = [r for r in rows if r[key] in LEVELS and r['rb'] in LEVELS]
        print('RB agreement', sum(r[key] == r['rb'] for r in pairs), '/', len(pairs))


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    capture = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    manifest = json.loads(bound(folder/'manifest.json',
                          'beb28d9f7572c437c2e7ecef9b91701bc06c66cbf25cd02d0f91706a6f9ead5f'))
    refs = json.loads(bound(folder/'scores.json',
                      '0502231c7cfd00aa9823365bb3bc6123c1ed917f810a09e80165c623584c6f2b'))
    rows = evaluate(capture, manifest, refs)
    report(rows)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(rows, out, allow_nan=False)
