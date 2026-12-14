# SPDX-License-Identifier: Apache-2.0
"""Contrast a constant median with the time-varying path on prior controls."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s375_score import references, scaled
from apta_s374_tempo import HASHES


def compare(base):
    data = (base/'s375-20261214/capture.json').read_bytes()
    require(sha(data) == '1048004d71facde65c660e74870c597686a43eab860122d1bf8b0b4ef3ef9705',
            'S375 capture changed')
    groups = json.loads(data)
    scores = []
    for name in HASHES:
        for (row, truth), cap in zip(references(base, name), groups[name], strict=True):
            require(row['pcm'] == cap['pcm'], 'wrong track')
            if delivery(row['raw']).bpm_x100 or truth is None:
                continue
            path = cap['paths']
            obs = [v for v in path if v is not None]
            fixed = [median(obs) if obs else None]*len(path)
            scores.append(dict(name=name, path=scaled(path, 1, truth, row['n']/48),
                               median=scaled(fixed, 1, truth, row['n']/48)))
    require(len(scores) == 34, 'contrast coverage')
    return scores


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rows = compare(args.base)
    with args.output.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    for live in (True, False):
        group = [r for r in rows if (r['name'] == 'live') == live]
        print('live' if live else 'MIDI', Counter((r['path']['passed'], r['median']['passed'])
                                                  for r in group))
        for key in ('path', 'median'):
            print(key, sum((Counter(r[key]['changes']) for r in group), Counter()))
