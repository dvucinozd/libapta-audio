# SPDX-License-Identifier: Apache-2.0
"""Keep single-anchor projections and Rekordbox event checks separate."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
from statistics import median
import sys

from apta_rekordbox_grid import Reference, _f1, read_reference, score
from apta_s341 import local, require, songs, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s404_quiet import original
from apta_s420_audit import dat
from apta_s429_capture import inputs, prior


def project(n, anchor, period, meter):
    require(0 <= anchor < n and 9600 <= period <= 72000 and meter in (3, 4), 'clock')
    ticks = range(math.ceil(-anchor/period), math.ceil((n-anchor)/period))
    events = [(i, round((anchor+i*period)/48)) for i in ticks
              if 0 <= anchor+i*period < n and round((anchor+i*period)/48)*48 < n]
    return Reference(n/48, 288000000/period, tuple(t for _, t in events),
                     tuple(t for i, t in events if i % meter == 0), meter, True)


def phase(beats, ref):
    residuals = [[] for _ in range(4)]
    offsets = set()
    for i, t in enumerate(beats):
        k = bisect_left(ref.beats, t)
        j = min(range(max(0, k-1), min(len(ref.beats), k+1)),
                key=lambda j: abs(t-ref.beats[j]))
        offsets.add(j-i)
        q = int(4*t/ref.duration_ms)
        require(0 <= q < 4, 'beat extent')
        residuals[q].append(t-ref.beats[j])
    return [median(v) if v else None for v in residuals], len(offsets) > 1


def assess(d, ref, anchor=None, period=None):
    s = score(d, ref)
    row = dict(song=True, bpm=bool(d.bpm_x100), match=s['tempo_ok'],
               grid=bool(d.beats), meter=bool(d.meter))
    if d.bpm_x100:
        row['error'] = abs(d.bpm_x100-ref.bpm_x100)/100
    if not d.beats:
        return row
    values, slip = phase([t for t, _, _ in d.beats], ref)
    row.update(passed=s['grid_ok'], whole=s['beat_f1'], worst=min(s['quarter_f1']),
               slip=slip, missing=None in values)
    if None not in values:
        change = abs(values[-1]-values[0])
        row.update(start=abs(values[0]), end=abs(values[-1]), change=change, drift=change > 70)
    if anchor is not None:
        near = [p for t, p, _ in d.beats if abs(t*48-anchor) <= .1*period]
        row.update(anchor=bool(near), anchor_meter=bool(near and d.meter),
                   anchor_bar=bool(d.meter and 0 in near))
    if d.meter:
        bars = [t for t, p, _ in d.beats if p == 0]
        def part(events, q):
            return [t for t in events if q <= t*4/ref.duration_ms < q+1]
        f = [_f1(part(bars, q), part(ref.bars, q)) for q in range(4)]
        row.update(numerator=s['meter_ok'], joint=s['joint'], meter_grid=s['grid_ok'],
                   bar=s['downbeat_f1'], bar_worst=min(f),
                   strong_joint=s['joint'] and min(f) >= .7)
        row.update({f'bar_q{i+1}': v for i, v in enumerate(f)})
    return row


def summarize(rows):
    counts = Counter()
    measures = defaultdict(list)
    for row in rows:
        for key, value in row.items():
            if isinstance(value, bool):
                counts[key] += value
            else:
                measures[key].append(value)
    return dict(counts=counts, measures={k: [len(v), min(v), median(v), max(v)]
                                         for k, v in measures.items()})


def report(base, data, path):
    verify(base)
    bound(path, 'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8')
    with path.open() as f:
        labels = {r['track']: r for r in csv.DictReader(f)}
    require(len(labels) == 60, 'label inventory')
    dj, events, bands = [], [], defaultdict(list)
    for row, (meta, old), frozen in zip(data, inputs(base), prior(base), strict=True):
        require(row['pcm'] == frozen['pcm'] and row['raw'] == old['raw'], 'DJ identity')
        r = labels[old['key']]
        anchor, period = int(r['downbeat_frame']), float(r['beat_period_frames'])
        require((r['meter_numerator'], r['meter_denominator']) == ('4', '4'), 'DJ meter')
        ref = project(meta['source_total_frames'], anchor, period, 4)
        item = assess(delivery(row['raw']), ref, anchor, period)
        dj.append(item)
        bands[int(ref.bpm_x100//1000)*10].append(item)
    for (p, _, _, _), (_, meta, src) in zip(dat(base, original(base)[1]), songs(base), strict=True):
        ref = read_reference(bound(local(meta['dat']), src['dat']), src['n'], 48000)
        require(ref.supported and ref.numerator == 4, 'DAT clock')
        events.append(assess(delivery(p['raw']), ref))
    require((len(dj), len(events)) == (59, 119), 'coverage')
    return dict(dj=summarize(dj), dat=summarize(events),
                bands={k: summarize(v)['counts'] for k, v in bands.items()})


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    result = report(Path(sys.argv[1]), data, Path(sys.argv[3]))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
