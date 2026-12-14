# SPDX-License-Identifier: Apache-2.0
"""Apply locked narrow proposals only to S356 full-song abstentions."""
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s375_octave import bands
from apta_s390_capture import analyze


def capture(base, work):
    verify(base)
    rows = []
    for _, item, record in songs(base):
        if delivery(record['raw']).bpm_x100:
            rows.append(dict(pcm=record['pcm'], raw=record['raw']))
        else:
            features = bands(decode(item, record, work/'input.wav'))
            rows.append(dict(pcm=record['pcm'], **analyze(features)))
        print(len(rows), flush=True)
    require(len(rows) == 119 and sum('raw' in row for row in rows) == 61, 'coverage')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        records = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
