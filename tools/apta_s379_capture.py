# SPDX-License-Identifier: Apache-2.0
"""Private full-song BPM reference cross-check using the S366 estimators."""
import argparse
from pathlib import Path

from apta_s341 import read, require, sha, songs
from apta_s341_audit import delivery
from apta_s366_capture import capture, decode_events


def selection(base):
    path = base/'s378-20261214/scores.json'
    require(sha(path.read_bytes()) == 'f6834fe6907b8a2cdd756b5b4e3e47b62f9384f7a5ca72ccd056c480a4ded66b',
            'changed scores')
    scores = [r for r in read(path) if r['name'] == 'full']
    items = []
    for entry, result in zip(songs(base), scores, strict=True):
        d = delivery(entry[2]['raw'])
        if (d.bpm_x100 and not d.beats) or any(
                g['counts'].get(k) for g in result['gaps'] for k in ('half', 'double')):
            items.append(entry)
    require(len(items) == len({r['pcm'] for _, _, r in items}) == 11, 'selection')
    return items


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('stage', choices=['features', 'events'])
    args = parser.parse_args()
    folder = Path(args.stage)
    if args.stage == 'features':
        capture(args.base, folder, selection)
    else:
        decode_events(Path('features'), folder, 11)
    require(sha((folder/'weights.json').read_bytes()) ==
            '8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109', 'ensemble')
