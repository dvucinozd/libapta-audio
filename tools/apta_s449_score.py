# SPDX-License-Identifier: Apache-2.0
"""S449 reference-dependent diagnostics. No changes to the S341 grid."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import sys

import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import delivery, pulses
from apta_s386_capture import bound
from apta_s429_score import assess, project, report
from apta_s446_score import S429
from apta_s448_capture import DJ
from apta_s449_capture import inventory


def records(path, digest, key):
    stream = io.StringIO(bound(path, digest).decode('utf-8-sig'))
    rows = list(csv.DictReader(stream))
    indexed = {Path(r[key]).name: r for r in rows}
    require(len(indexed) == len(rows) == 60, 'unique inventory')
    return indexed


def conversion(seconds, bpm):
    require(40 <= bpm <= 300 and seconds >= 0, 'invalid reference')
    period = format(48000*60/bpm, '.6f')
    return str(round(seconds*48000)), period, format(float(period), '.9g')


def lineage(base, labels, html, export, original):
    parent = labels.parent
    meta = json.loads(bound(parent/'frozen-manifest.json',
                      '7bb9f7db1344756daf200f9fa3c5e86b1791c8b0eb5ada348f479f3ef9455873'))
    bound(parent.parent/'build_staging.py',
          'b5178e28619c645982c88d7f70485bc050b722a243e9b42b5797b70e9bde9a7c')
    bound(parent.parent/'gen_verification.py',
          'dd2dde50fb4deaf2ffb0763c86a82aaaefa21ffabe0160d7265e35f8292478ca')
    initial = records(original, 'f9675f1f7dd3819ed0c0aa25a1044ada4ba2069bf5485b7fc14eda59d58a85a3',
                      'track_id')
    frozen = records(labels, meta['labels_sha256'], 'track')
    require(set(frozen) == set(meta['track_ids']), 'frozen IDs')
    staging = records(parent/'staging-labels.csv',
                      '4ec53c0471f599a02fd81a3a52f43911ca3b94c21da8339b5fb0dc7f3ef3dfcb', 'source')
    verified = records(export, '0b51016bdffbc4da2e97babf7e1f87b22542be5384381d4066a396d68c1bf70a',
                       'file')
    page = bound(html, '42279c934aa112ba06d2eff6bd2b2bd2e16378b01c4dc19bfefb7d3f3943f830')
    tracks, _ = json.JSONDecoder().raw_decode(page.decode().split('const TRACKS=', 1)[1])
    defaults = {Path(t['file']).name: t for t in tracks}
    require(len(tracks) == 60 and set(defaults) == set(staging) == set(verified), 'workbench')
    rows = []
    for item in inventory(base):
        name = item['file']
        old, v, s = defaults[name], verified[name], staging[name]
        src = initial.pop(old['id'])
        require(src['canonical_sha256'] == item['sha256'] and
                float(src['rekordbox_bpm']) == float(old['bpm']) and
                round(float(src['downbeat_frame'])/48000, 3) == float(old['downbeat_s']) and
                int(src['downbeat_frame']) == round(float(src['reference_downbeat_ms'])*48),
                'original reference')
        f = frozen[item['track']]
        require(old['id'] == v['track_id'] and v['exclude'] == '0', 'export identity')
        seconds, bpm = float(v['downbeat_seconds']), float(v['bpm'])
        anchor, staged, period = conversion(seconds, bpm)
        require(s['downbeat_frame'] == f['downbeat_frame'] == anchor and
                s['beat_period_frames'] == staged and f['beat_period_frames'] == period and
                s['meter_numerator'] == f['meter_numerator'] == v['meter'] == '4' and
                0 <= int(anchor) < item['source_total_frames'], 'timing lineage')
        require(int(src['downbeat_frame']) == int(anchor), 'frame changed')
        rows.append((item, int(anchor), float(period), seconds == float(old['downbeat_s']),
                     bpm == float(old['bpm'])))
    require(not initial, 'unused provisional labels')
    return rows


def direction(differences):
    if len(differences) < 8:
        return 'unknown'
    return sign(np.median(differences, axis=0))


def sign(v):
    if np.all(v > 0):
        return 'first'
    if np.all(v < 0):
        return 'second'
    return 'unknown'


def contrast(env, beats, halves):
    return direction(pulses(env, beats) - pulses(env, halves))


def compare(env, grid, ref, anchor, period):
    duration = ref.duration_ms
    def inside(t):
        return 70 <= t <= duration-70

    direct = 'edge'
    if inside(anchor-period/2) and inside(anchor+period/2):
        neighbours = pulses(env, [anchor-period/2, anchor+period/2])
        direct = sign(pulses(env, [anchor])[0] - neighbours.mean(axis=0))
    nearby = sorted((t for t in ref.beats if inside(t) and inside(t+period/2)),
                    key=lambda t: abs(t-anchor))[:16]
    local = contrast(env, nearby, [t+period/2 for t in nearby])
    halves = [(a+b)/2 for a, b in zip(grid, grid[1:])]
    quarter = []
    for q in range(4):
        pairs = [(t, h) for t, h in zip(grid, halves) if inside(t) and inside(h)
                 and q*duration/4 <= t and h < (q+1)*duration/4]
        quarter.append(contrast(env, [a for a, _ in pairs], [b for _, b in pairs]))
    full = quarter[0] if len(set(quarter)) == 1 else 'unknown'
    close = [k for k, times in [('grid', grid), ('middle', halves)]
             if min(abs(t-anchor) for t in times) <= .1*period]
    require(len(close) <= 1, 'overlapping phases')
    return dict(anchor=close[0] if close else 'neither', direct=direct, local=local,
                full=full, quarter=quarter)


def summarize(rows):
    return dict(count=len(rows), prefill_anchor=sum(r['same'] for r in rows),
                prefill_bpm=sum(r['tempo'] for r in rows),
                **{k: Counter(r[k] for r in rows) for k in ('anchor', 'direct', 'local', 'full')},
                combinations=Counter('/'.join(r[k] for k in ('anchor', 'direct', 'local', 'full'))
                                     for r in rows),
                quarters=[Counter(r['quarter'][i] for r in rows) for i in range(4)])


def audit(base, labels, html, export, original, digest):
    dj = json.loads(bound(base/'s446-20261219/capture.json', DJ))
    control = report(base, dj, labels)
    require(sha(json.dumps(control, sort_keys=True, allow_nan=False).encode()) == S429, 'grades')
    manifest = json.loads(bound(Path('envelopes/manifest.json'), digest))
    groups = {'pass': [], 'dispute': []}
    rows = lineage(base, labels, html, export, original)
    eligible = [r for r in rows if 2880000 <= r[0]['source_total_frames'] <= 28800000]
    for (meta, anchor, period, same, tempo), row in zip(eligible, dj, strict=True):
        d = delivery(row['raw'])
        if not d.beats:
            continue
        pcm = row['pcm']
        data = bound(Path('envelopes')/(pcm+'.npy'), manifest.pop(pcm))
        env = np.load(io.BytesIO(data), allow_pickle=False)
        n = meta['source_total_frames']
        require(env.shape == (1+(n-1920)//480, 2) and np.isfinite(env).all(), 'flux')
        ref = project(n, anchor, period, 4)
        grade = assess(d, ref, anchor, period)
        detail = compare(env, [t for t, _, _ in d.beats], ref, anchor/48, period/48)
        require(grade['anchor'] == (detail['anchor'] == 'grid'), 'anchor parity')
        groups['pass' if grade['passed'] else 'dispute'].append(dict(detail, same=same, tempo=tempo))
    require(not manifest and [len(v) for v in groups.values()] == [45, 5], 'coverage')
    return dict(verified=len(rows), original_frame_matches=len(rows), same_anchor=sum(r[3] for r in rows),
                same_tempo=sum(r[4] for r in rows),
                groups={k: summarize(v) for k, v in groups.items()})


if __name__ == '__main__':
    result = audit(*map(Path, sys.argv[1:6]), sys.argv[6])
    with Path(sys.argv[7]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False, indent=2)
        out.write('\n')
