# SPDX-License-Identifier: Apache-2.0
"""Capture model events for S411 new deliveries without chart timing."""
import json
import shutil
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


def features(base, work, start=0):
    root = Path(work).resolve()
    require(root.parts[:2] == ('/', 'mnt') and len(root.parts[2]) == 1, 'mounted drive')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        def entries(base):
            path = Path(tmp)/'input.mp3'
            windows = PureWindowsPath(root.parts[2]+':/', *path.parts[3:])
            skip = start
            for i, (old, new, package) in enumerate(zip(previous(base), archived(base)[94:],
                                                         packages(base), strict=True)):
                digest, z, names = package
                require(digest == old['source'], 'source')
                if addition(old, new):
                    if skip:
                        skip -= 1
                        continue
                    audio = z.read(names[0])
                    path.write_bytes(audio)
                    yield i, dict(path=str(windows)), dict(n=old['n'], pcm=old['pcm'],
                                                          source=sha(audio))
        dest = Path('suffix' if start else 'features')
        capture(base, dest, entries)
        require(len(list(dest.glob('*.npy'))) == 34-start, 'coverage')


def checked(folder, index, pcm):
    import numpy as np
    meta = (folder/f'{index}.json').read_bytes()
    row = json.loads(meta)
    path = folder/f'{index}.npy'
    require(row['pcm'] == pcm and sha(path.read_bytes()) == row['activation'], 'feature')
    a = np.load(path, allow_pickle=False)
    require(a.ndim == 2 and a.shape[1] == 2 and len(a) and np.isfinite(a).all(), 'RNN')
    for seq in row['beat_this']:
        require(np.isfinite(seq).all() and (np.diff(seq) > 0).all(), 'Beat This')
    return [sha(meta), row['activation']]


def resume(base, work, source, start, digest):
    from madmom.models import DOWNBEATS_BLSTM
    weights = [sha(Path(p).read_bytes()) for p in DOWNBEATS_BLSTM]
    require(sha(json.dumps(weights).encode()) == WEIGHTS, 'ensemble')
    keys = [o['pcm'] for o, p in zip(previous(base), archived(base)[94:], strict=True)
            if addition(o, p)]
    require(len(keys) == len(set(keys)) == 34 and 0 < start < 34, 'selection')
    prefix = [checked(source, i, keys[i]) for i in range(start)]
    require(sha(json.dumps(prefix).encode()) == digest, 'prefix')
    features(base, work, start)
    dest = Path('features')
    dest.mkdir()
    shutil.copyfile('suffix/weights.json', dest/'weights.json')
    for i, pcm in enumerate(keys):
        folder, index = (source, i) if i < start else (Path('suffix'), i-start)
        for ext in ('.npy', '.json'):
            shutil.copyfile(folder/f'{index}{ext}', dest/f'{i}{ext}')
        hashes = checked(dest, i, pcm)
        require(i >= start or prefix[i] == hashes, 'prefix changed')


if __name__ == '__main__':
    base, stage = Path(sys.argv[1]), sys.argv[2]
    if stage == 'resume':
        resume(base, sys.argv[3], Path(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
        stage = 'features'
    elif stage == 'features':
        features(base, sys.argv[3])
    else:
        require(stage == 'events', 'stage')
        bound(Path('features/weights.json'), WEIGHTS)
        decode_events(Path('features'), Path('events'), 34)
    bound(Path(stage)/'weights.json', WEIGHTS)
