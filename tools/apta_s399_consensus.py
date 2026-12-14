# SPDX-License-Identifier: Apache-2.0
"""Host-only quarter vote on fixed S398 numeric window evidence."""
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s386_capture import bound


def choose(windows, rates):
    if not rates or len(windows) < 4:
        return 0
    size, extra = divmod(len(windows), 4)
    start, selected = 0, 0
    for q in range(4):
        count = size + (q < extra)
        block = windows[start:start+count]
        start += count
        scores = []
        for rate in rates:
            votes = [next((weight for weight, peak in zip((3, 2, 1), w[1:], strict=True)
                           if abs(peak-rate)*100 <= rate), 0) for w in block]
            scores.append((sum(votes), votes.count(3), rate))
        scores.sort(reverse=True)
        score, first, winner = scores[0]
        rival = scores[1][0] if len(scores) > 1 else 0
        if (first*3 < count*2 or score*2 < 3*rival or
                (selected and winner != selected)):
            return 0
        selected = winner
    return selected


def inputs(folder):
    return json.loads(bound(folder/'capture.json',
                      '22e79c2d2a3976310c44008f8130bdc6a367fcb9d798f12926ae66afcf57050a'))


def route(p):
    if delivery(p['raw']).bpm_x100:
        return dict(pcm=p['pcm'], raw=p['raw'])
    return dict(pcm=p['pcm'], bpm=choose(p['windows'], p['rates']))


if __name__ == '__main__':
    rows = [[route(p) for p in group] for group in inputs(Path(sys.argv[1]))]
    output = Path(sys.argv[2])
    with output.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(output.read_bytes()))
