# SPDX-License-Identifier: Apache-2.0
"""Reference-assisted ceiling for frozen S387/S390 octave choices."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s387_capture import decide, packages
from apta_s390_capture import transfer
from apta_s390_score import evaluate_set
from apta_s394_score import updated


def candidates(rate):
    return round(100*rate), round(200*rate)


def audit(record, points):
    parts = record['parts']
    require(len(parts) == 4 and all(80 <= r <= 95 for r, _ in parts), 'quarter clocks')
    rate = median(r for r, _ in parts)
    paired, joint = record['paired'], record['joint']
    require(decide(parts) == paired and joint in (0, paired), 'decision mismatch')
    if not points:
        return dict(hit='unknown', quarters=None, paired='unknown', joint='unknown')
    clocks = candidates(rate)
    hits = [grade(v, points) == 'correct' for v in clocks]
    quarters = sum(any(grade(v, points) == 'correct' for v in candidates(r))
                   for r, _ in parts)
    aligned = sum(abs(r-rate) <= .01*rate for r, _ in parts)
    if not any(hits):
        outcome = 'no_base'
    elif not paired:
        outcome = 'rate_split' if aligned < 3 else 'contrast_split'
    else:
        outcome = grade(paired, points)
    return dict(hit=('slow', 'fast')[hits.index(True)] if any(hits) else 'miss',
                quarters=quarters, paired=outcome, joint='veto' if paired and not joint else outcome,
                error_pct=min(abs(v*points[0][1]/6000000-1)*100 for v in clocks))


def load_sets(base):
    src = base/'s394-20261214'
    data = json.loads(bound(src/'capture.json',
                      'b47b03296f9fea025db751356a3c0180d92c35e8164c062b779684cb3e89c68a'))[1:]
    revised = json.loads(bound(src/'scores.json',
                         '10051391be8a2eb6236ad68a8a51b38fe7af4b24430ace8cc41fc923450d8476'))[1:]
    original = json.loads(bound(base/'s390-20261214/scores.json',
                          'd7df17089d2224325976b1c61e82f7a65980cab365e0d041d1acb81a524cd319'))
    for i, (records, old, new) in enumerate(zip(data, original, revised, strict=True)):
        folder = base/('s387-20261214' if i == 0 else 's390-20261214')
        require(evaluate_set(records, folder, i == 0) == old, 'linear scores')
        require(evaluate_set(updated(records), folder, i == 0) == new, 'Lanczos scores')
        sources = packages(folder) if i == 0 else transfer(folder)
        rows = []
        for p, s, (digest, z, names) in zip(records, old, sources, strict=True):
            require(digest == p['source'], 'source')
            status, points = reference(z.read(names[1]), names[0], p['n']/48)
            require(status == s['status'], 'reference')
            rows.append(dict(before=s['before'], matched=s['matched'], group=s['group'],
                             linear=audit(p, points), lanczos=audit(p['revised'], points)))
        yield rows


def report(rows):
    for method in ('linear', 'lanczos'):
        print(method, 'coverage', Counter(r[method]['hit'] for r in rows),
              'quarters', Counter(r[method]['quarters'] for r in rows))
        for name, subset in [('existing', [r for r in rows if r['before'] != 'absent']),
                             ('missing', [r for r in rows if r['before'] == 'absent'])]:
            print(name, Counter(r[method]['hit'] for r in subset))
            if name == 'missing':
                for key in ('paired', 'joint'):
                    print(key, Counter(r[method][key] for r in subset))


if __name__ == '__main__':
    sets = list(load_sets(Path(sys.argv[1])))
    require(list(map(len, sets)) == [32, 26], 'coverage')
    for cohort in sets:
        report(cohort)
    with Path(sys.argv[2]).open('x') as out:
        json.dump(sets, out, allow_nan=False)
