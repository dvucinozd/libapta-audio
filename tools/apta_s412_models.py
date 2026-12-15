# SPDX-License-Identifier: Apache-2.0
"""Capture model events for S411 new deliveries without chart timing."""
import json
from pathlib import Path, PureWindowsPath
import sys
import tempfile

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s366_capture import capture, decode_events
from apta_s386_capture import bound
from apta_s408_capture import packages
from apta_s409_capture import previous


WEIGHTS = '8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109'


def archived(base):
    return json.loads(bound(base/'s411-20261214/capture.json',
                      'b1d041dfcd5f57ddd89abb8723450ae6e1ba1bfdf2d6eb3ffaa179f17d7f8f4f'))


def addition(old, new):
    require(old['pcm'] == new['pcm'], 'order')
    return not delivery(old['raw']).bpm_x100 and delivery(new['raw']).bpm_x100 > 0


def features(base, work):
    root = Path(work).resolve()
    require(root.parts[:2] == ('/', 'mnt') and len(root.parts[2]) == 1, 'mounted drive')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        def entries(base):
            path = Path(tmp)/'input.mp3'
            windows = PureWindowsPath(root.parts[2]+':/', *path.parts[3:])
            for i, (old, new, package) in enumerate(zip(previous(base), archived(base)[94:],
                                                         packages(base), strict=True)):
                digest, z, names = package
                require(digest == old['source'], 'source')
                if addition(old, new):
                    audio = z.read(names[0])
                    path.write_bytes(audio)
                    yield i, dict(path=str(windows)), dict(n=old['n'], pcm=old['pcm'],
                                                          source=sha(audio))
        capture(base, Path('features'), entries)
        require(len(list(Path('features').glob('*.npy'))) == 34, 'coverage')


if __name__ == '__main__':
    base, stage = Path(sys.argv[1]), sys.argv[2]
    if stage == 'features':
        features(base, sys.argv[3])
    else:
        require(stage == 'events', 'stage')
        bound(Path('features/weights.json'), WEIGHTS)
        decode_events(Path('features'), Path('events'), 34)
    bound(Path(stage)/'weights.json', WEIGHTS)
