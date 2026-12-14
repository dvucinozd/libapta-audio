# SPDX-License-Identifier: Apache-2.0
"""Capture beats on the nine failed S356 grids, using the S366 estimators."""
import argparse
from pathlib import Path

from apta_s341 import read, require, sha, songs, verify
from apta_s366_capture import capture, decode_events


def disputed(base):
    scores = read(base / 's356-20261213/scored.json')
    rows = [entry for entry, s in zip(songs(base), scores, strict=True)
            if not s['raw']['passed'] and 'beat=' in entry[2]['raw']]
    require(len(rows) == 9, 'disputed grid count')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--features', type=Path)
    args = parser.parse_args()
    verify(args.base)
    if args.features:
        decode_events(args.features, args.output, len(disputed(args.base)))
    else:
        capture(args.base, args.output, disputed)
    require(sha((args.output / 'weights.json').read_bytes()) ==
            '8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109',
            'changed ensemble')
