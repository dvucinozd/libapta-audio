# SPDX-License-Identifier: Apache-2.0
"""Repeat S366 inference on every S402 native tempo-only output."""
from pathlib import Path, PureWindowsPath
import sys
import tempfile

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s366_capture import capture, decode_events
from apta_s386_capture import bound
from apta_s402_capture import sources
from apta_s404_quiet import original


def selected(base):
    for p, (digest, z, names) in zip(original(base)[2], sources(base/'s402-20261214'),
                                      strict=True):
        require(p['source'] == digest, 'package')
        d = delivery(p['raw'])
        if d.bpm_x100 and not d.beats:
            yield p, z.read(names[0])


def features(base, work):
    # Reuse the S341 decoder and its Windows-path, source and PCM validation.
    root = Path(work).resolve()
    require(root.parts[:2] == ('/', 'mnt') and len(root.parts[2]) == 1, 'mounted drive')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        def entries(base):
            path = Path(tmp)/'input.mp3'
            windows = PureWindowsPath(root.parts[2]+':/', *path.parts[3:])
            for i, (p, audio) in enumerate(selected(base)):
                path.write_bytes(audio)
                yield i, dict(path=str(windows)), dict(n=p['n'], pcm=p['pcm'], source=sha(audio))
        capture(base, Path('features'), entries)
        require(len(list(Path('features').glob('*.npy'))) == 5, 'coverage')


if __name__ == '__main__':
    base, stage = Path(sys.argv[1]), sys.argv[2]
    if stage == 'features':
        features(base, sys.argv[3])
    else:
        require(stage == 'events', 'stage')
        decode_events(Path('features'), Path('events'), 5)
    bound(Path(stage)/'weights.json',
          '8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109')
