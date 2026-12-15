# SPDX-License-Identifier: Apache-2.0
"""Aggregate paired timing with frozen grade and model bindings."""
import json
from pathlib import Path
from statistics import mean, median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s418_capture import groups
from apta_s418_score import models
from apta_s419_timing import repeat


def support(windows):
    return mean(mean(map(repeat, w)) if w else 0 for w in windows)


def stats(tracks):
    scores = list(map(support, tracks))
    windows = sum(tracks, [])
    pairs = [p for w in windows for p in w]
    stats = dict(tracks=len(tracks), windows=len(windows), empty=windows.count([]),
                 pairs=len(pairs), supported=sum(map(repeat, pairs)),
                 complete=sum(all(x is not None for pulse in p for x in pulse) for p in pairs),
                 low=min(scores), median=median(scores), high=max(scores))
    for i, key in enumerate(('strong', 'intermediate')):
        pulses = [p[i] for p in pairs]
        offsets = [[p[j] for p in pulses if p[j] is not None] for j in (0, 1)]
        offsets.append([b-a for a, b in pulses if None not in (a, b)])
        stats[key] = [median(v)*512/48 if v else None for v in offsets]
    return stats


def separation(target, controls):
    if len(target) != 4 or not controls or any(not any(t) for t in target+controls):
        return 'inconclusive'
    return 'separated' if min(map(support, target)) > max(map(support, controls)) else 'reject'


def score(base, data):
    host = models(base)
    sets = {}
    counts = {}
    for _, old, z, names, rates in groups(base):
        _, pts = reference(z.read(names[1]), names[0], old['n']/48)
        tests, votes = data.pop(old['pcm']), host.pop(old['pcm'])
        require(tests.keys() == votes.keys() == rates.keys(), 'pairing')
        for k, v in rates.items():
            w, model = tests[k], votes[k]
            require(len(w) == len(model['paired']) == max(1, old['n']//576000), 'windows')
            label = grade(v, pts)
            group = ('fix' if label == 'half' and model['decision'] == 'double' else
                     'slow' if label == 'correct' and v <= 10000 else label)
            sets.setdefault(k, {}).setdefault(group, []).append(w)
            counts[k] = counts.get(k, 0)+1
    require(not data and not host and counts == dict(s415=34, s416_primary=7,
            s416_challenge=33, s417_primary=9), 'coverage')
    target = sets['s417_primary']['fix']
    checks = {k: separation(target, sets[k].get('slow', []))
              for k in ('s417_primary', 's416_primary', 's416_challenge')}
    return dict(checks=checks, groups={k: {g: stats(t) for g, t in s.items()}
                                       for k, s in sets.items()})


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    with Path(sys.argv[3]).open('x') as out:
        json.dump(score(Path(sys.argv[1]), data), out, sort_keys=True, allow_nan=False)
