# SPDX-License-Identifier: Apache-2.0
"""Score frozen S427 proposals and count search work separately."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s420_audit import inventory
from apta_s425_score import score as previous
from apta_s426_pairs import choices
from apta_s427_capture import select


def evaluate(row, pts):
    v = row['value']
    first = grade(row['first']/10, pts)
    result = grade(v, pts)
    c = Counter([result])
    if first == 'correct':
        c['first_good'] += 1
        c['confirmed' if result == 'correct' else 'withheld_good' if not v else 'harm'] += 1
    elif result == 'correct':
        c['fixed'] += 1
    elif pts and not v:
        c['unresolved'] += 1
    if row['rates'] and grade(row['rates'][0], pts) == 'correct' and not v:
        c['unused_rank_one'] += 1
    if len(row['scans']) < 2:
        c['no_second'] += 1
    elif row['rates'] and row['rates'][0] in row['hits'][1] and not v:
        c['rival_veto'] += 1
    if v:
        if v in row['hits'][0]:
            c['also_first_'+result] += 1
        if row['third']:
            c['third_rival_'+result] += 1
        c['scan2_'+grade(row['scans'][1]/10, pts)] += 1
    return c


def passed(groups):
    return bool(groups['S356']['fixed'] and
                any(c['fixed'] for k, c in groups.items() if k != 'S356') and
                not any(c[k] for c in groups.values()
                        for k in ('half', 'double', 'other', 'unknown')))


def score(base, rows):
    prior = choices(base)
    frozen = json.loads(bound(base/'s425-20261216/score.json',
                        'fc725ea5f104272c24e1f0ecc4a9acd0c9731bbf68bb8616d611540a27fbd51d'))
    require(previous(base, prior) == frozen, 'S425 grades')
    groups, subsets, work = defaultdict(Counter), defaultdict(Counter), defaultdict(list)
    refs = ((name, p, pts) for name, group in inventory(base) if name != 'S408'
            for p, pts, _, _ in group)
    for old, row, (name, p, pts) in zip(prior, rows, refs, strict=True):
        require(row['pcm'] == p['pcm'], 'reference order')
        if old['state'] != 'absent':
            require(row == old, 'bypass')
            groups[name]['kept'] += 1
            continue
        scans, bins = row['scans'], row['bins']
        require(len(scans) == len(bins) and 1 <= len(scans) <= 3 and
                scans[0] == old['first'] and all(n >= 0 for n in bins), 'scan geometry')
        require(row == dict(old, scans=scans, bins=bins, **select(old['rates'], scans)),
                'selector replay')
        c = evaluate(row, pts)
        groups[name].update(c)
        origin = 'DAT' if name == 'S356' else 'charts'
        vote = grade(old['choice'], pts)
        if vote == 'correct' and grade(old['first']/10, pts) != 'correct':
            vote = 'fix'
        subsets[origin+'_'+vote].update(c)
        work[origin].append((bins[0], bins[1] if len(bins) > 1 else 0))
    costs = {k: [[sum(v), median(v), max(v)] for v in zip(*values)]
             for k, values in work.items()}
    return dict(passed=passed(groups), groups=groups, subsets=subsets, bins=costs)


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[2]))
    report = score(Path(sys.argv[1]), data)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False)
