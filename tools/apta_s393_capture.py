# SPDX-License-Identifier: Apache-2.0
"""Capture fixed host outputs without manifest or reference input."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s375_octave import bands
from apta_s382_capture import run
from apta_s387_capture import diagnostic
from apta_s390_capture import analyze


def capture(base, folder, work, *, analyzer=analyze):
    verify(base)
    paths = sorted(folder.glob('*.wav'))
    require(len(paths) == 20, 'inventory')
    rows = []
    wav = work/'input.wav'
    for path in paths:
        wav.write_bytes(path.read_bytes())
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and
                    60*48000 <= n <= 600*48000, 'geometry')
            pcm = f.readframes(n)
            require(len(pcm) == n*4, 'short read')
        raw = run([base/'s356-20261213/control', wav]).stdout.decode()
        result = analyzer(bands(pcm))
        old = diagnostic(pcm)
        require(old['paired'] == result['paired'] and
                list(map(list, old['parts'])) == result['parts'], 'S387 mismatch')
        rows.append(dict(pcm=sha(pcm), n=n, raw=raw, **result))
        del pcm
    require(len({r['pcm'] for r in rows}) == 20, 'duplicates')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        records = capture(Path(sys.argv[1]), Path(sys.argv[2]), Path(work))
    out = Path(sys.argv[3])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
