# SPDX-License-Identifier: Apache-2.0
"""S446 aggregate development report. Score only frozen delivery records."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import read_reference
from apta_s341 import local, read, require, sha, songs
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s429_capture import inputs
from apta_s429_score import assess, project, report as baseline, summarize
from apta_s432_beats import check

S429 = 'ad89951f06d33097f8713fe2436291f21a96f52aa85dc0a077e399569e58fd11'
FIELDS = ('bpm', 'grid', 'meter', 'downbeat', 'joint')
OUTPUTS = ('none', 'wave_only', 'tempo_only', 'grid_only', 'numbered')


def output(d, columns):
    require(columns in (0, 466) and (not d.meter or d.beats) and
            (not d.beats or d.bpm_x100), 'inconsistent delivery')
    if d.meter:
        return 'numbered'
    if d.beats:
        return 'grid_only'
    if d.bpm_x100:
        return 'tempo_only'
    return 'wave_only' if columns else 'none'


def decisions(item):
    # S429 joint requires a passing grid, matching numerator and downbeat
    # F1 >= .80. Score downbeats independently as well, at the same cut.
    return dict(bpm=item['match'] if item['bpm'] else None,
                grid=item.get('passed'), meter=item.get('numerator'),
                downbeat=item['bar'] >= .8 if item['meter'] else None,
                joint=item.get('joint'))


def tally(pairs):
    summary = {}
    for key in FIELDS:
        c = Counter(dict(correct=0, wrong=0, missing=0, withheld_correct=0, withheld_wrong=0))
        for before, after in pairs:
            a, b = before[key], after[key]
            if b is not None:
                require(b == a, 'unexpected decision change')
                c['correct' if b else 'wrong'] += 1
            elif a is None:
                c['missing'] += 1
            else:
                c['withheld_correct' if a else 'withheld_wrong'] += 1
        require(sum(c.values()) == len(pairs), 'accounting')
        summary[key] = dict(c, emitted=c['correct'] + c['wrong'], eligible=len(pairs))
    return summary


def references(base, labels, dj):
    for (meta, old), frozen in zip(inputs(base), dj, strict=True):
        label = labels[old['key']]
        anchor = int(label['downbeat_frame'])
        period = float(label['beat_period_frames'])
        yield 'dj', frozen, project(meta['source_total_frames'], anchor, period, 4), (anchor, period)
    for _, meta, frozen in songs(base):
        ref = read_reference(bound(local(meta['dat']), frozen['dat']), frozen['n'], 48000)
        yield 'dat', frozen, ref, ()


def inventory(base, rows):
    # Already exposed S350 inputs. Hash inequality is not artist independence.
    folder = base/'s350-20261213'
    clips = []
    for group in ('new', 'last', 'prior', 'old'):
        for row, grade in zip(read(folder/f'{group}.json'),
                              read(folder/f'{group}-raw/scored.json'), strict=True):
            require(row['name'] == grade['name'] and delivery(row['raw']).meter == grade['m'],
                    'clip identity')
            clips.append((row['pcm'], grade['tm']))
    require(len(clips) == 740, 'clip count')
    full = {row['pcm'] for row in rows}
    return dict(counts=Counter(m for _, m in clips), distinct_pcm=len({p for p, _ in clips}),
                exact_full_overlap=sum(p in full for p, _ in clips), full_distinct_pcm=len(full))


def evaluate(base, data, path):
    dj = json.loads(bound(Path('capture.json'),
                          'c19458c1d2fff259cbb5d899e41d57a8fa30c3a63958ea7d7941cb5495756781'))
    control = baseline(base, dj, path)
    require(sha(json.dumps(control, sort_keys=True, allow_nan=False).encode()) == S429,
            'S429 mismatch')
    with path.open() as f:
        labels = {row['track']: row for row in csv.DictReader(f)}
    cohorts = {'dj': [], 'dat': []}
    for row, (group, frozen, ref, args) in zip(data['rows'], references(base, labels, dj), strict=True):
        require((row['group'], row['pcm'], row['raw']) == (group, frozen['pcm'], frozen['raw']),
                'source or delivery mismatch')
        require(row['columns'] == 466 and 0 <= row['fingerprint'] < 2**32, 'overview')
        check(row['raw'], row['published'])
        pair = [delivery(row[k]) for k in ('raw', 'published')]
        grades = [assess(d, ref, *args) for d in pair]
        cohorts[group].append((pair, grades))
    out = {}
    for group, records in cohorts.items():
        require(summarize([g[0] for _, g in records]) == control[group], 'score parity')
        decisions_by_mode = [[decisions(item) for item in grades] for _, grades in records]
        modes = {}
        for i, mode in enumerate(('raw', 'published')):
            counts = Counter(dict.fromkeys(OUTPUTS, 0))
            counts.update(output(p[i], 466) for p, _ in records)
            modes[mode] = dict(outputs=counts,
                               metrics=tally([(g[0], g[i]) for g in decisions_by_mode]),
                               beats=sum(len(p[i].beats) for p, _ in records),
                               bar_marks=sum(phase == 0 for p, _ in records
                                             for _, phase, _ in p[i].beats))
        wrong_grid = [g[0] for _, g in records if g[0].get('passed') is False]
        out[group] = dict(modes, overview=len(records),
                          grid_fail_with_correct_bpm=sum(item['match'] for item in wrong_grid),
                          wrong_bpm_with_grid=sum(not item['match'] for item in wrong_grid),
                          aligned_meter=sum(g[0].get('meter_grid', False) for _, g in records))
    out['exposed_controls'] = inventory(base, data['rows'])
    return out


if __name__ == '__main__':
    data = json.loads(bound(Path('delivery.json'), sys.argv[2]))
    result = evaluate(Path(sys.argv[1]), data, Path(sys.argv[3]))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False, indent=2)
