# SPDX-License-Identifier: Apache-2.0
"""Describe signed evidence on frozen matched proposals without regrading."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound


def describe(records, scores):
    windows, tracks = Counter(), Counter()
    for r, s in zip(records, scores, strict=True):
        if not s['matched'] or 'quarters' not in r:
            continue
        require(s['prior'] == 'absent' and s['before'] in ('correct', 'half', 'double'),
                'unexpected proposal')
        target = int(s['group'] == 'fast')
        kind = s['before']
        delta = []
        for q in r['quarters']:
            for pair in q['scores']:
                diff = pair[target]-pair[1-target]
                delta.append(diff)
                windows[kind, 'total'] += 1
                windows[kind, 'target higher'] += int(diff > 0)
                windows[kind, 'neither positive'] += int(max(pair) <= 0)
                windows[kind, 'votes'] += int(max(pair) >= .08 and abs(diff) >= .05)
        tracks[kind, 'positive median' if median(delta) > 0 else 'nonpositive median'] += 1
    return windows, tracks


if __name__ == '__main__':
    data, grades = map(Path, sys.argv[1:])
    capture = bound(data, 'c7a3399fef193d9c16032f71de5dda5360caabb74b697df8bbdd8bd438244a16')
    scores = bound(grades, 'c6d7c646ae5b5a98be2b406f17b5a7a9357688622604dd7ca0f4535bcf44496c')
    print(describe(json.loads(capture), json.loads(scores)))
