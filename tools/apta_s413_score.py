# SPDX-License-Identifier: Apache-2.0
"""Pair frozen signatures with unchanged S412 scores."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s412_score import score
from apta_s413_intervals import capture, MANIFEST, MODELS


def summarize(rows, old):
    groups = {}
    for row, prior in zip(rows, old, strict=True):
        group = prior['group']
        for model, x, bpm in zip(MODELS, row['streams'], prior['rates'], strict=True):
            require(x['before'] == bpm, 'prior rate')
            stable = bpm is not None
            after = x['after'] is not None
            flags = [k for k in ('gap', 'split', 'switch', 'drift') if x[k]]
            key = model + (' stable' if stable else ' unstable')
            for name in (key, key+' '+group):
                counts = groups.setdefault(name, Counter())
                counts['total'] += 1
                counts.update(flags or ['none'])
                if x['gap'] or x['split']:
                    counts['isolated'] += 1
                if after != stable:
                    counts['lost' if stable else 'recovered'] += 1
                if not after and not stable:
                    counts['unresolved'] += 1
                if not stable and x['switch'] and not after:
                    counts['persistent_switch'] += 1
    return groups


if __name__ == '__main__':
    base = Path(sys.argv[1])
    rows = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    require(capture(base) == rows, 'interval replay')
    prior = json.loads(bound(Path('score.json'),
                       '82e1b282eb25cc902c9362703a5e1e84325883554922d829bb7d65dc1e2a9124'))
    require(score(base, MANIFEST) == prior, 'S412 replay')
    result = summarize(rows, prior)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False, indent=2)
