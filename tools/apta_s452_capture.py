# SPDX-License-Identifier: Apache-2.0
"""Paired lag maxima from one S341 pass before grading."""
import json
import math
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, verify
from apta_s382_capture import run
from apta_s405_trace import build, branch
from apta_s446_capture import sources as songs
from apta_s451_capture import instrument, sources


def probe(src, work):
    src = instrument(src, work)
    term = 'dots[k] / libm::sqrtf(energy * rights[k])'
    site = 'scores[k] = '+term
    require(src.count(site) == 1, 'raw site')
    return src.replace(site, 'std::eprintln!("raw {} {}", first + k as u32, '+term+');\n        '+site)


def maxima(lines):
    result = []
    for prefix in ('strength', 'raw'):
        scores = [(int(k), float(v)) for s in lines if s.startswith(prefix+' ')
                  for _, k, v in [s.split()]]
        if not scores and lines[-1] in ('stop short', 'stop silence'):
            result.append(0)
            continue
        require([k for k, _ in scores] == list(range(19, 141))
                and all(math.isfinite(v) for _, v in scores), 'lag inventory')
        k, v = max(scores, key=lambda p: p[1])
        result.append(k if v > 0 else 0)
    if result[0] or any(s.startswith('lag ') for s in lines):
        require([int(s.split()[1]) for s in lines if s.startswith('lag ')] == result[:1], 'winner')
    return result


def inputs(base, audio, tmp):
    for group, row, wav in sources(base, tmp):
        yield group, row['pcm'], row['raw'], wav
    wav = tmp/'input.wav'
    for group, pcm, raw in songs(base, audio, wav):
        yield group, pcm, raw, wav


def capture(base, audio):
    verify(base)
    work = Path('probe').resolve()
    exe = build(base, work, transform=lambda src: probe(src, work))
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for group, pcm, raw, wav in inputs(base, audio, Path(tmp)):
            observed = run([exe, wav])
            require(observed.stdout == raw.encode(), 'S341 parity')
            lines = observed.stderr.decode().splitlines()
            branch(lines, raw)
            rows.append(dict(group=group, pcm=pcm, winners=maxima(lines)))
            if len(rows) % 25 == 0:
                print(len(rows), flush=True)
    require(len(rows) == 934, 'coverage')
    with Path('paired.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)


if __name__ == '__main__':
    capture(*map(Path, sys.argv[1:]))
