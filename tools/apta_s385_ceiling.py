# SPDX-License-Identifier: Apache-2.0
"""Post-score reference-only feasibility check. Never expose a selected tempo."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s385_capture import selection
from apta_s385_score import evaluate, grade, reference


def possible(ref):
    clock, _ = ref
    low = max(4000, math.floor(99*clock))
    high = min(30000, math.ceil(101*clock))
    return any(grade(value, ref) == 'correct' for value in range(low, high+1))


def count(folder, data, original):
    rows = evaluate(folder, data, '4c1389878c82e9f06ea8e9edd0390c571549d8c41dbe17c76245cfae4b4b7f02')
    require(sha(original) == 'f6956d2dec18ef7f98419761f7a47b62950eaa8578f4a8bab127668d74bd715a'
            and json.loads(original) == rows, 'frozen scores')
    counts = Counter()
    for item, p in zip(selection(folder), json.loads(data), strict=True):
        if p['reason'] == 'duration':
            continue
        _, ref = reference((folder/Path(item['path']).with_suffix('.csv').name).read_bytes(),
                           p['n']/48)
        if ref is not None:
            counts[p['reason'], possible(ref)] += 1
    return counts


if __name__ == '__main__':
    folder, capture, scores = map(Path, sys.argv[1:])
    print(count(folder, capture.read_bytes(), scores.read_bytes()))
