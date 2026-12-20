# SPDX-License-Identifier: Apache-2.0
"""Capture S460 local windows for the remaining DJ population, without clocks."""
import json
from pathlib import Path
import sys
import tempfile

import numpy as np

from apta_s341 import require, verify
from apta_s380_capture import estimate
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s429_capture import identity, inputs
from apta_s460_local import ENV, fold

DJ = 'c19458c1d2fff259cbb5d899e41d57a8fa30c3a63958ea7d7941cb5495756781'
EXCLUDE = '10b08432e2fd8b95c2fb3e5caf4a8f870bf97ac2b2cc227adf2d9de79011a53b'


def population(base):
    dj = json.loads(bound(base/'s446-20261219/capture.json', DJ))
    controls = json.loads(bound(base/'s460-20261220/controls.json', EXCLUDE))
    keys = {r['pcm'] for r in dj}
    require(len(keys) == len(dj) == 59 and len(set(controls)) == len(controls) == 2
            and set(controls) <= keys, 'control partition')
    return dj, set(controls)


def windows(bins, frames):
    rows = estimate(bins, frames)
    for i, row in enumerate(rows):
        first = (i*3*48000+511)//512
        part = bins[first:first+1125]
        require(len(part) == 1125, 'window length')
        row['local'] = fold(part, first, row['path'])
    return rows


def capture(base, audio):
    verify(base)
    env = base/'s380-20261214/probe/target/release/wav-audit'
    bound(env, ENV)
    dj, controls = population(base)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp)/'input.wav'
        for (meta, old), frozen in zip(inputs(base), dj, strict=True):
            if frozen['pcm'] in controls:
                continue
            data = (audio/meta['file']).read_bytes()
            key = identity(data, meta)
            require(key == frozen['pcm'], 'DJ PCM')
            wav.write_bytes(data)
            del data
            observed = run([env, wav])
            require(observed.stdout == frozen['raw'].encode() == old['raw'].encode(), 'S341 parity')
            bins = np.frombuffer(observed.stderr, dtype='<f4').reshape(-1, 2).astype(float)
            rows.append(dict(pcm=key, windows=windows(bins, meta['source_total_frames'])))
            print(len(rows), flush=True)
    require(len(rows) == 57, 'inventory')
    return rows


if __name__ == '__main__':
    rows = capture(*map(Path, sys.argv[1:]))
    with Path('windows.json').open('x') as out:
        json.dump(rows, out, sort_keys=True, allow_nan=False)
