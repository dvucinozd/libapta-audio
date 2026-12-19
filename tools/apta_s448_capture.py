# SPDX-License-Identifier: Apache-2.0
"""Select exposed S429 cases separately from audio-only inference."""
import csv
import json
from pathlib import Path, PureWindowsPath
import sys

from apta_s341 import read, require
from apta_s341_audit import delivery
from apta_s366_capture import capture, decode_events
from apta_s386_capture import bound
from apta_s429_capture import inputs
from apta_s429_score import assess, project, report

DJ = 'c19458c1d2fff259cbb5d899e41d57a8fa30c3a63958ea7d7941cb5495756781'
WEIGHTS = '8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109'


def select(base, path, audio):
    dj = json.loads(bound(Path('capture.json'), DJ))
    report(base, dj, path)
    with path.open() as f:
        labels = {r['track']: r for r in csv.DictReader(f)}
    cases, controls = [], []
    for (meta, old), frozen in zip(inputs(base), dj, strict=True):
        label = labels[old['key']]
        n = meta['source_total_frames']
        ref = project(n, int(label['downbeat_frame']), float(label['beat_period_frames']), 4)
        grade = assess(delivery(frozen['raw']), ref)
        if grade['grid']:
            target = controls if grade['passed'] else cases
            target.append(dict(path=str(PureWindowsPath(audio)/meta['file']),
                               pcm=frozen['pcm'], source=meta['sha256'], n=n))
    require((len(cases), len(controls)) == (5, 45), 'DJ grades')
    return cases + controls[:5]


def sources(base):
    rows = read(Path('selection.json'))
    require(len(rows) == len({r['pcm'] for r in rows}) == 10, 'selection')
    return [(i, row, row) for i, row in enumerate(rows)]


if __name__ == '__main__':
    base = Path(sys.argv[1])
    if sys.argv[2] == 'select':
        with Path('selection.json').open('x') as out:
            json.dump(select(base, Path(sys.argv[3]), sys.argv[4]), out)
    elif sys.argv[2] == 'capture':
        capture(base, Path('features'), sources)
    elif sys.argv[2] == 'single':
        index = int(sys.argv[3])
        require(0 <= index < 10, 'capture index')
        capture(base, Path(f'item-{index}'), lambda b: [sources(b)[index]])
    elif sys.argv[2] == 'assemble':
        target = Path('batch')
        target.mkdir()
        for i, row in enumerate(sources(base)):
            folder = Path(f'item-{i}')
            weights = bound(folder/'weights.json', WEIGHTS)
            require(read(folder/'0.json')['pcm'] == row[2]['pcm'], 'capture order')
            for ext in ('.json', '.npy'):
                (target/f'{i}{ext}').write_bytes((folder/f'0{ext}').read_bytes())
        (target/'weights.json').write_bytes(weights)
    elif sys.argv[2] == 'decode':
        bound(Path('batch/weights.json'), WEIGHTS)
        decode_events(Path('batch'), Path('events'), 10)
    else:
        raise ValueError('unknown stage')
