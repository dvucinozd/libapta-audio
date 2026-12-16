# SPDX-License-Identifier: Apache-2.0
"""Paired meter policy costs, using unchanged S429 and clip grades."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import read_reference, score
from apta_s341 import local, read, require, sha, songs
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s429_capture import inputs
from apta_s429_score import project
from apta_s430_score import audit
from apta_s431_capture import GROUPS, validate


def references(base, path, outputs):
    banks = json.loads(bound(base/'s430-20261216/banks.json',
                       '6ee1730374fa6d85d05f8484d4b03940ca04e0cf8e0a41b72d1d41c9b6993971'))
    frozen = bound(base/'s430-20261216/score.json',
                   '3022c2a3f33889961327c1ff69b067989e406fc4aef20f54acb3d2c90e4a3e91')
    require(json.dumps(audit(base, banks, path), sort_keys=True, allow_nan=False).encode()
            == frozen, 'S430 replay')
    with path.open() as f:
        labels = {r['track']: r for r in csv.DictReader(f)}

    def status(raw, ref):
        s = score(delivery(raw), ref)
        return 'joint' if s['joint'] else 'dispute' if s['grid_ok'] else 'bad_grid'

    for m, old in inputs(base):
        if delivery(old['raw']).meter:
            r = labels[old['key']]
            ref = project(m['source_total_frames'], int(r['downbeat_frame']),
                          float(r['beat_period_frames']), 4)
            yield 'dj', old['raw'], status(old['raw'], ref), 4
    for _, m, old in songs(base):
        if delivery(old['raw']).meter:
            ref = read_reference(bound(local(m['dat']), old['dat']), old['n'], 48000)
            yield 'dat', old['raw'], status(old['raw'], ref), 4
    for group, _ in GROUPS:
        folder = base/'s350-20261213'
        for r, label in zip(read(folder/f'{group}.json'),
                            read(folder/f'{group}-raw/scored.json'), strict=True):
            require(r['name'] == label['name'] and delivery(r['raw']).meter == label['m'],
                    'clip identity')
            if label['m']:
                yield group, r['raw'], 'joint' if label['joint'] else 'nonpass', label['tm']
    data = bound(outputs/'s341-wav-gap-20261213/candidate.txt',
                 'ce1146274244c2e4566c8af0d702db4e9cb54115ab930e1851b5539156915e78')
    for stage, numerator in [('296', 4), ('301', 3)]:
        src, = outputs.glob(f's{stage}*/*.wav')
        raw, = ['track='+s for s in data.decode().split('track=') if s.startswith(src.stem+'\n')]
        d = delivery(raw)
        require(d.meter == numerator and len(d.beats) == 1200 and d.bpm_x100 == 12000,
                'synthetic control')
        yield stage, raw, 'synthetic', numerator


def passed(groups):
    return (all(groups[k]['dispute_removed'] for k in ('dj', 'dat')) and
            not any(c['joint_removed'] or c['synthetic_removed'] for c in groups.values()))


def evaluate(base, data, path, outputs):
    groups = defaultdict(Counter)
    for row, (group, raw, grade, meter) in zip(data, references(base, path, outputs), strict=True):
        require(row['group'] == group and sha(raw.encode()) == row['before'], 'pairing')
        validate(raw, row['after'], row['votes'])
        names = [group]
        if group in dict(GROUPS):
            names += ['clips', 'clips_three' if meter == 3 else 'clips_other']
        for name in names:
            c = groups[name]
            c['count'] += 1
            c[grade+('_kept' if row['votes'] >= 3 else '_removed')] += 1
            c['beats'] += len(delivery(raw).beats)
            c['votes_'+str(row['votes'])] += 1
    require(len(data) == 237 and groups['clips']['count'] == 200, 'inventory')
    return dict(passed=bool(passed(groups)), groups=groups)


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    result = evaluate(Path(sys.argv[1]), data, Path(sys.argv[3]), Path(sys.argv[4]))
    with Path(sys.argv[5]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
