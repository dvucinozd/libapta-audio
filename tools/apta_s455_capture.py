# SPDX-License-Identifier: Apache-2.0
"""Retain both S452 score vectors privately, without timing labels."""
from itertools import islice
import json
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s451_capture import sources
from apta_s452_capture import maxima
from apta_s453_peaks import PAIRS, TRACE, select

EXE = '4c79fe5bba7eb747df69530966d6a894eadd8c9dcae32fcfd6711175644cbf00'


def vectors(lines, trace, winners):
    require(maxima(lines) == winners, 'S452 winners')
    require([s for s in lines if not s.startswith('raw ')] == trace, 'S451 trace')
    result = {}
    for key in ('raw', 'strength'):
        values = [float(s.split()[2]) for s in lines if s.startswith(key+' ')]
        require(len(values) == 122, 'full vector')
        result[key] = dict(values=values, peaks=select(values)['peaks'])
    return result


def capture(base):
    verify(base)
    folder = base/'s452-20261220/retry'
    exe = folder/'probe/target/release/wav-audit'
    bound(exe, EXE)
    pairs = json.loads(bound(folder/'paired.json', PAIRS))
    traces = json.loads(bound(base/'s451-20261220/retry/trace.json', TRACE))
    result = []
    with tempfile.TemporaryDirectory() as tmp:
        clips = islice(sources(base, Path(tmp)), 740)
        for (group, row, wav), prev, trace in zip(clips, pairs[:740], traces[:740], strict=True):
            require(group == prev['group'] == trace['group'] and
                    row['pcm'] == prev['pcm'] == trace['pcm'], 'input order')
            observed = run([exe, wav])
            require(observed.stdout == row['raw'].encode(), 'S341 stdout')
            data = vectors(observed.stderr.decode().splitlines(), trace['lines'], prev['winners'])
            result.append(dict(pcm=row['pcm'], **data))
            if len(result) % 100 == 0:
                print(len(result), flush=True)
    require(len(result) == 740, 'coverage')
    return result


if __name__ == '__main__':
    rows = capture(Path(sys.argv[1]))
    with Path('vectors.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
