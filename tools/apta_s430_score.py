# SPDX-License-Identifier: Apache-2.0
"""Reference-assisted rotation bounds only, never choose production outputs."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import _f1, read_reference, score
from apta_s341 import local, require, songs
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s429_capture import inputs
from apta_s429_score import project, report
from apta_s430_capture import archived, banks


def rotation(options, ref):
    scores = []
    for q in range(5):
        def region(times):
            if q == 0:
                return times
            return [t for t in times if q-1 <= 4*t/ref.duration_ms < q]
        scores.append([_f1(region(times), region(ref.bars)) for times in options])
    winners = [v.index(max(v)) if v.count(max(v)) == 1 else None for v in scores]
    stable = (winners[0] is not None and len(set(winners)) == 1 and
              max(scores[0]) >= .8 and all(max(v) >= .7 for v in scores[1:]))
    return dict(scores=scores, winners=winners, stable=stable)


def evaluate(raw, options, ref, anchor=None, period=None):
    require(options == banks(raw), 'ordinal banks')
    d = delivery(raw)
    original = score(d, ref)
    if not (options and original['grid_ok']):
        return None
    item = rotation(options, ref)
    item['control'] = original['joint']
    require(item['scores'][0][0] == original['downbeat_f1'], 'bar replay')
    if anchor is not None:
        direct = [p for t, p, _ in d.beats if abs(t*48-anchor) <= .1*period]
        item['anchor'] = direct == [item['winners'][0]]
    return item


def summarize(rows):
    groups = defaultdict(Counter)
    details = defaultdict(list)
    for r in rows:
        key = 'control' if r['control'] else 'dispute'
        c = groups[key]
        c['count'] += 1
        c['anchor'] += r.get('anchor', False)
        c['stable'] += r['stable']
        c['winner_'+str(r['winners'][0])] += 1
        if r['stable']:
            j = r['winners'][0]
            details[key].append(min(v[j] for v in r['scores'][1:]))
        for j, v in enumerate(r['scores'][0]):
            c[f'passing_rotation_{j}'] += v >= .8
    return dict(groups=groups, minimum_quarter={k: min(v) for k, v in details.items()})


def audit(base, data, path):
    dj = archived(base)
    frozen = bound(base/'s429-20261216/score.json',
                   'ad89951f06d33097f8713fe2436291f21a96f52aa85dc0a077e399569e58fd11')
    # S429 tempo band keys are integers in memory and strings in JSON.
    replay = json.dumps(report(base, dj, path), sort_keys=True, allow_nan=False).encode()
    require(replay == frozen, 'S429 replay')
    with path.open() as f:
        labels = {r['track']: r for r in csv.DictReader(f)}
    counts = Counter()
    rows = defaultdict(list)
    for options, (m, old) in zip(data['dj'], inputs(base), strict=True):
        r = labels[old['key']]
        anchor, period = int(r['downbeat_frame']), float(r['beat_period_frames'])
        ref = project(m['source_total_frames'], anchor, period, 4)
        d = delivery(old['raw'])
        counts['beats'] += len(d.beats)
        if d.meter:
            counts['metered_beats'] += len(d.beats)
            counts['bars'] += len(options[0])
        item = evaluate(old['raw'], options, ref, anchor, period)
        if item:
            rows['dj'].append(item)
    for options, (_, m, src) in zip(data['dat'], songs(base), strict=True):
        ref = read_reference(bound(local(m['dat']), src['dat']), src['n'], 48000)
        item = evaluate(src['raw'], options, ref)
        if item:
            rows['dat'].append(item)
    require((len(rows['dj']), len(rows['dat'])) == (12, 17), 'passing meter grids')
    return dict(counts=counts, results={k: summarize(v) for k, v in rows.items()}, rows=rows)


if __name__ == '__main__':
    data = json.loads(bound(Path('banks.json'), sys.argv[2]))
    result = audit(Path(sys.argv[1]), data, Path(sys.argv[3]))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
