# SPDX-License-Identifier: Apache-2.0
"""Whole-song checks on S387 proposals. No chart input."""
import io
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

import numpy as np

from apta_s341 import require, sha
from apta_s375_octave import bands
from apta_s386_capture import bound, capture_audio
from apta_s387_capture import decide, evidence, packages


def transfer(folder):
    pins = bound(folder/'bindings',
                 '5a84af9d62258622276d5f2596a4e97c424fa69e54626a40f0877c678c120e91')
    hashes = pins.decode().splitlines()
    require(len(hashes) == len(set(hashes)) == 26, 'inventory')
    for i, digest in enumerate(hashes):
        with ZipFile(io.BytesIO(bound(folder/f'{i}.osz', digest))) as z:
            names = sorted(n for n in z.namelist() if not n.lower().endswith('.jpg'))
            names.sort(key=lambda n: Path(n).suffix.lower())
            require([Path(n).suffix.lower() for n in names] == ['.mp3', '.osu'], 'members')
            yield digest, z, names


def veto(paired, cue):
    fast = paired >= 15000
    slow = paired/(200 if fast else 100)
    rate, contrast = cue
    return paired if (abs(rate-slow) <= .01*slow and
                      (contrast if fast else -contrast) >= .01) else 0


def analyze(x, *, evidence=evidence):
    delta = np.diff(x, axis=0)
    attacks = np.maximum(0, delta)
    parts = [list(evidence(q)) for q in np.array_split(attacks, 4)]
    paired = decide(parts)
    spectral = evidence(abs(delta-delta.mean(axis=1, keepdims=True)))
    rhythmic = evidence(attacks.mean(axis=1, keepdims=True))
    a, b = veto(paired, spectral), veto(paired, rhythmic)
    return dict(parts=parts, paired=paired, cues=[spectral, rhythmic],
                spectral=a, rhythmic=b, joint=a and b)


def capture(base, folder, work, *, diagnostic=None):
    seen = {r['pcm'] for r in json.loads(bound(base/'s386-20261214/capture.json',
            '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))}
    dev = base/'s387-20261214'
    original = json.loads(bound(dev/'capture.json',
                          '49bc5ee81c9eb1de1590a7ddeeb6283fcd56e94cdc114b78d99e1810aa75a8f0'))
    result = []
    for sources in (packages(dev), transfer(folder)):
        rows = capture_audio(base, sources, work, exclude=seen,
                             diagnostic=diagnostic or (lambda pcm: analyze(bands(pcm))))
        if not result:
            for old, new in zip(original, rows, strict=True):
                require(all(new[k] == v for k, v in old.items()), 'S387 replay')
        seen.update(r['pcm'] for r in rows)
        result.append(rows)
    return result


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        records = capture(Path(sys.argv[1]), Path.cwd(), Path(tmp))
    output = Path(sys.argv[2])
    with output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(output.read_bytes()))
