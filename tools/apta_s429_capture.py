# SPDX-License-Identifier: Apache-2.0
"""Replay full DJ WAVs without opening the timing annotations."""
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s423_capture import identity, inputs


def prior(base):
    return json.loads(bound(base/'s423-20261216/capture.json',
                      'f49ee0b571cfd6eaf320c9296cca35246117cb17fcad66528abfb34496027518'))


def capture(base, audio, wav):
    verify(base)
    rows = []
    for (meta, old), frozen in zip(inputs(base), prior(base), strict=True):
        data = (audio/meta['file']).read_bytes()
        pcm = identity(data, meta)
        require(pcm == frozen['pcm'] and not frozen['duplicate'], 'PCM')
        wav.write_bytes(data)
        raw = run([base/'s356-20261213/control', wav]).stdout.decode()
        require(raw == old['raw'] == frozen['raw'], 'S341 replay')
        rows.append(dict(pcm=pcm, raw=raw))
        print(len(rows), flush=True)
    require(len({r['pcm'] for r in rows}) == len(rows) == 59, 'inventory')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(sys.argv[2]), Path(work)/'input.wav')
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print(sha(path.read_bytes()))
