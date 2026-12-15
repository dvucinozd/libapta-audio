# SPDX-License-Identifier: Apache-2.0
"""Class coverage gate for the frozen S417 delivery set."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s416_capture import slow
from apta_s417_capture import inputs


def eligible(counts):
    return counts['correct'] > 0 and counts['half'] > 0


def screen(base, rows):
    counts = Counter()
    for row, (p, _, z, names) in zip(rows, inputs(base), strict=True):
        require(row['pcm'] == p['pcm'] and row['n'] == p['n'], 'binding')
        raw = row['result']['raw']
        if delivery(p['raw']).bpm_x100:
            require(raw == p['raw'] and not row['primary'], 'prior')
            counts['prior'] += 1
            continue
        value = delivery(raw).bpm_x100
        require(row['primary'] == slow(value), 'rate')
        if not row['primary']:
            counts['fast' if value else 'absent'] += 1
            continue
        _, pts = reference(z.read(names[1]), names[0], row['n']/48)
        counts[grade(value, pts)] += 1
    return dict(counts=counts, eligible=eligible(counts))


if __name__ == '__main__':
    rows = json.loads(bound(Path('replay.json'), sys.argv[2]))
    print(json.dumps(screen(Path(sys.argv[1]), rows), sort_keys=True))
