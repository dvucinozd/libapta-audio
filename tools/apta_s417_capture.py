# SPDX-License-Identifier: Apache-2.0
"""Replay S411 on the separate S402 archive without reading charts."""
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s402_capture import sources
from apta_s403_capture import paired
from apta_s409_capture import previous
from apta_s416_capture import deliveries


def separate(records, prior):
    for field in ('source', 'pcm'):
        keys = {p[field] for p in records}
        require(len(keys) == len(records) and keys.isdisjoint(p[field] for p in prior),
                field+' overlap')


def inputs(base):
    records = json.loads(bound(base/'s402-20261214/capture.json',
                         '94cbcbd54460a073c0b6e2b7d2896e073478d2813df966f4f2883ab1739832f4'))
    require(len(records) == 78, 'inventory')
    separate(records, previous(base)+sum(paired(base), []))
    for p, (digest, z, names) in zip(records, sources(base/'s402-20261214'), strict=True):
        require(p['source'] == digest, 'package')
        yield p, p, z, names


if __name__ == '__main__':
    base, mount = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
    require(mount.parts[:2] == ('/', 'mnt'), 'drive')
    rows = []
    with tempfile.TemporaryDirectory(dir=mount) as tmp, tempfile.TemporaryDirectory() as work:
        for _, row in deliveries(base, Path(tmp), Path(work), inputs(base)):
            rows.append(row)
            print(len(rows), flush=True)
    require(len(rows) == 78, 'coverage')
    path = Path('replay.json')
    with path.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(path.read_bytes()))
