# SPDX-License-Identifier: Apache-2.0
"""Label-free private replay of S374 evidence on the S356 abstentions."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery, flux
import apta_s374_tempo as tempo


def summarize(pcm, frames, expected):
    env = flux(pcm)
    windows = tempo.estimate(env, frames)
    require([w['path'] for w in windows] == expected, 'path changed')
    observed = [v for v in expected if v is not None]
    samples = np.frombuffer(pcm, '<i2').reshape(-1, 2)
    for i, win in enumerate(windows):
        start = i*300
        e = tempo.evidence(env[max(0, start-2):start+1198])
        win['strength'] = float(e.max())
        win['all_peaks'] = tempo.peaks(e+tempo.PRIOR)
        require(win['peaks'] == (win['all_peaks'] if e.max() >= .10 else []), 'peak mismatch')
        x = samples[start*480:(start+1200)*480].astype(float)/32768
        win['db'] = float(10*np.log10(max(1e-12, np.mean(x*x))))
    return dict(windows=windows, median=float(np.median(observed)) if observed else None)


def capture(base, work):
    verify(base)
    require(sha(Path(tempo.__file__).read_text().encode()) ==
            'eb2ed18ffe30b1956657ba53db1fe5e56464578e4ac612d1be851172e6322bfc',
            'S374 code changed')
    data = (base/'s375-20261214/capture.json').read_bytes()
    require(sha(data) == '1048004d71facde65c660e74870c597686a43eab860122d1bf8b0b4ef3ef9705',
            'S375 capture changed')
    rows = []
    for (_, item, row), old in zip(songs(base), json.loads(data)['full'], strict=True):
        require(row['pcm'] == old['pcm'], 'wrong track')
        if delivery(row['raw']).bpm_x100:
            require(old['raw'] == row['raw'], 'changed bypass')
            continue
        pcm = decode(item, row, work/'input.wav')
        rows.append(dict(pcm=row['pcm'], reason=old['reason'],
                         **summarize(pcm, row['n'], old['paths'])))
        print(len(rows), flush=True)
    require(len(rows) == 58, 'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.base, Path(work))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
