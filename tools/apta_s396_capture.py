# SPDX-License-Identifier: Apache-2.0
"""Capture S387 and S390 together without opening chart labels."""
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, sha
from apta_s375_octave import bands
from apta_s386_capture import bound, capture_audio, packages
from apta_s390_capture import analyze


def replay(folder, records):
    previous = json.loads(bound(folder/'capture.json',
                          '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    require(len(records) == 44, 'inventory')
    for row, old in zip(records, previous, strict=True):
        require(all(row[k] == v for k, v in old.items()), 'S386 capture mismatch')


if __name__ == '__main__':
    base = Path(sys.argv[1])
    folder = base/'s386-20261214'
    with tempfile.TemporaryDirectory() as work:
        records = capture_audio(base, packages(folder), Path(work),
                                diagnostic=lambda pcm: analyze(bands(pcm)))
    replay(folder, records)
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
