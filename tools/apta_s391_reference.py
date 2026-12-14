# SPDX-License-Identifier: Apache-2.0
"""Compare the four S390 transfer half rates with local Rekordbox clocks."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

from apta_s341 import require
from apta_s386_capture import bound
from apta_s389_reference import collect, prepare, score
from apta_s390_capture import transfer
from apta_s390_score import evaluate_set


def choose(records, scores):
    chosen = [(p['pcm'], i, s['joint']) for i, (p, s) in enumerate(zip(records, scores, strict=True))
              if s['matched'] and s['before'] == 'absent' and s['paired'] == 'half']
    require(Counter(k for _, _, k in chosen) == Counter(half=3, absent=1), 'cohort')
    return {i: (f'APTA-S391-{j:02}.wav', records[i], k)
            for j, (_, i, k) in enumerate(sorted(chosen), 1)}


def selection(folder):
    records = json.loads(bound(folder/'capture.json',
                         '33dd298ef615e56adb5d1ba962a6a1267a33e0279799ba92fc3a905259485d05'))[1]
    scores = json.loads(bound(folder/'scores.json',
                        'd7df17089d2224325976b1c61e82f7a65980cab365e0d041d1acb81a524cd319'))[1]
    require(evaluate_set(records, folder, False) == scores, 'S390 transfer replay')
    return choose(records, scores)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--collect', type=Path)
    args = parser.parse_args()
    if args.prepare:
        with tempfile.TemporaryDirectory() as work:
            prepare(args.folder, Path(work), select=selection, sources=transfer)
    elif args.collect:
        collect(args.folder, args.collect, select=selection, prefix='APTA-S391-')
    else:
        rows = score(args.folder, select=selection, sources=transfer)
        print(Counter((r['kind'], r['vote']) for r in rows))
        with Path('scores.json').open('x') as out:
            json.dump(rows, out, allow_nan=False)
