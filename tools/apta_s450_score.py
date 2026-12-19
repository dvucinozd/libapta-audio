# SPDX-License-Identifier: Apache-2.0
"""Independent SWD meter and downbeat scoring, after freezing host outputs."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys
from xml.etree import ElementTree

from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s369_score import sync
from apta_s370_phase import timing
from apta_s386_capture import bound
from apta_s432_beats import check
from apta_s446_score import evaluate
from apta_s448_score import REPORT, S446
from apta_s450_capture import archive


def meter(xml):
    root = ElementTree.fromstring(xml)
    signatures = {(t.findtext('beats'), t.findtext('beat-type')) for t in root.findall('.//time')}
    if signatures == {('3', '4')}:
        return 3
    if signatures == {('4', '4')}:
        return 4
    return None


def starts(points, duration):
    require(len(points) > 2 and 0 <= points[0][0] and
            all(t <= duration for t, i in points if i.is_integer()) and
            all(a < b and i < j for (a, i), (b, j) in zip(points, points[1:])), 'bar geometry')
    require(not points[-1][1].is_integer(), 'missing terminal marker')
    bars = [(round(1000*t), i) for t, i in points if i.is_integer()]
    require([i for _, i in bars] == list(range(1, int(points[-1][1])+1)), 'bar numbering')
    return [t for t, _ in bars]


def annotations(z, name, kind):
    data = z.read(f'02_Annotations/ann_audio_{kind}/{name}.csv')
    return csv.DictReader(data.decode('utf-8-sig').splitlines(), delimiter=';')


def grade(d, numerator, bars, duration_ms):
    summary = Counter(missing=int(not d.meter), wrong=0, correct=0, bar_pass=0,
                      bar_quarters=0, both=0)
    if d.meter:
        match = d.meter == numerator
        summary['correct' if match else 'wrong'] += 1
        measures = [t for t, phase, _ in d.beats if phase == 0]
        scores = timing(measures, bars, duration_ms)
        whole = scores['whole'] >= .80
        summary.update(bar_pass=int(whole), bar_quarters=int(scores['passed']),
                       both=int(whole and match))
    return summary


def score(base, z, rows):
    verify(base)
    require(len(rows) == len({row['pcm'] for row in rows}) == 46, 'audio coverage')
    shapes = {}
    takes = defaultdict(set)
    counts = defaultdict(Counter)
    supported = {k: Counter() for k in (3, 4)}
    for row in rows:
        name = row['name']
        song, take = name.rsplit('_', 1)
        m = meter(z.read(f'01_RawData/score_musicxml/{song}.xml'))
        if not m:
            continue
        takes[song].add(take)
        points = [(float(r['start']), float(r['measure'])) for r in annotations(z, name, 'measure')]
        shape = [i for _, i in points]
        require(shapes.setdefault(song, shape) == shape, 'paired measures')
        duration = row['n']/48000
        bars = starts(points, duration)
        notes = [float(r['start']) for r in annotations(z, name, 'note')]
        lag, peak = sync(row['onset'], notes)
        aligned = lag is not None and abs(lag) <= 70 and peak >= .10
        raw = delivery(row['raw'])
        parity = check(row['raw'], row['published'])
        counts[m].update(recordings=1, bars=len(bars),
                         terminal_past_end=int(points[-1][0] > duration), bpm=parity['bpm'], grids=parity['grids'],
                         beats=parity['beats'], raw_meter=int(bool(raw.meter)),
                         published_meter=int(bool(delivery(row['published']).meter)),
                         supported=int(aligned), supported_bpm=int(aligned and bool(raw.bpm_x100)),
                         supported_grid=int(aligned and bool(raw.beats)))
        if aligned:
            supported[m].update(grade(raw, m, bars, duration*1000))
    require(len(takes) == 9 and all(v == {'HU33', 'SC06'} for v in takes.values())
            and [counts[k]['recordings'] for k in (3, 4)] == [14, 4], 'target inventory')
    return dict(inventory=counts, aligned_only=supported)


def regress(base, labels):
    # S446 evaluator expects its DJ capture in the current directory.
    history = json.loads(bound(base/'s446-20261219/delivery.json', S446))
    result = evaluate(base, history, labels)
    require(sha(json.dumps(result, sort_keys=True, indent=2, allow_nan=False).encode()) == REPORT,
            'S446 mismatch')
    clips = defaultdict(Counter)
    for group in ('new', 'last', 'prior', 'old'):
        folder = base/'s350-20261213'
        for r, g in zip(read(folder/f'{group}.json'), read(folder/f'{group}-raw/scored.json'),
                        strict=True):
            d = delivery(r['raw'])
            require(r['name'] == g['name'] and d.meter == g['m'], 'clip identity')
            m = g['tm']
            clips[m].update(count=1, emitted=int(bool(d.meter)), grid=int(bool(d.beats)),
                            numerator_match=int(bool(m and m == d.meter)),
                            joint=int(g['joint']))
    require([clips[m]['count'] for m in (3, 4)] == [50, 665] and
            sum(g['joint'] for g in clips.values()) == 47, 'S350 grades')
    return dict(clips=clips, aligned_bars=sum(result[k]['aligned_meter'] for k in ('dj', 'dat')),
                joint=sum(result[k]['raw']['metrics']['joint']['correct'] for k in ('dj', 'dat')))


if __name__ == '__main__':
    base, labels = map(Path, sys.argv[1:3])
    rows = json.loads(bound(Path('swd.json'), sys.argv[3]))
    with archive() as z:
        result = score(base, z, rows)
    result['development'] = regress(base, labels)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
