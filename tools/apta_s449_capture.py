# SPDX-License-Identifier: Apache-2.0
"""S449 private PCM evidence. No annotation input."""
import io
import json
from pathlib import Path
import sys
import wave

import numpy as np

from apta_1_1_freeze_corpus import opaque_id
from apta_s341 import require, sha
from apta_s341_audit import delivery, flux
from apta_s386_capture import bound
from apta_s448_capture import DJ

INVENTORY = '2fde991ddf548ee7864f3086a51c3dc9e1056366ffab23f21272193b3311818c'


def inventory(base):
    data = bound(base/'recorded-20261022/spent-development.private.json', INVENTORY)
    return json.loads(data)['tracks']


def capture(base, audio, folder):
    dj = iter(json.loads(bound(base/'s446-20261219/capture.json', DJ)))
    folder.mkdir()
    manifest = {}
    seen = set()
    for meta in inventory(base):
        data = (audio/meta['file']).read_bytes()
        digest = sha(data)
        key = opaque_id(digest)
        require(key == meta['track'] and key not in seen and digest == meta['sha256'], 'source')
        seen.add(key)
        n = meta['source_total_frames']
        with wave.open(io.BytesIO(data)) as wav:
            require(wav.getparams()[:4] == (2, 2, 48000, n), 'audio geometry')
            pcm = wav.readframes(n)
        require(len(pcm) == n*4, 'partial audio')
        if not 2880000 <= n <= 28800000:
            continue
        row = next(dj)
        require(sha(pcm) == row['pcm'], 'DJ PCM')
        if not delivery(row['raw']).beats:
            continue
        path = folder/(row['pcm']+'.npy')
        np.save(path, flux(pcm), allow_pickle=False)
        manifest[row['pcm']] = sha(path.read_bytes())
        print(len(manifest), flush=True)
    require(len(seen) == 60 and next(dj, None) is None and len(manifest) == 50, 'coverage')
    with (folder/'manifest.json').open('x') as out:
        json.dump(manifest, out, sort_keys=True)


if __name__ == '__main__':
    capture(*map(Path, sys.argv[1:]))
