# SPDX-License-Identifier: Apache-2.0
"""Separate reference-assisted access from S425 blind selection."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s420_audit import inventory
from apta_s421_score import attribute
from apta_s425_select import freeze


def assess(row, pts):
    rates, choice = row['rates'], row['choice']
    first = grade(row['first']/10, pts)
    labels = [grade(v, pts) for v in rates]
    hit = labels.index('correct')+1 if 'correct' in labels else 0
    vote = grade(choice, pts)
    result = Counter(['first_'+first, 'rank1_'+(labels or ['absent'])[0],
                      'access_'+(str(hit) if pts else 'unknown'), 'vote_'+vote])
    if choice:
        result['selected_'+str(rates.index(choice)+1)] += 1
        if vote == 'correct':
            result['confirmed' if first == 'correct' else
                   'recovered' if first == 'absent' else 'fixed'] += 1
        elif first == 'correct':
            result['harmed'] += 1
    elif hit:
        result['available_unused'] += 1
    return result


def passed(groups):
    return bool(groups['S356']['fixed'] and
                any(c['fixed'] for k, c in groups.items() if k != 'S356') and
                not any(c['vote_'+k] for c in groups.values()
                        for k in ('half', 'double', 'other', 'unknown')))


def score(base, rows):
    require(rows == freeze(base), 'decision replay')
    traces = json.loads(bound(base/'s421-20261215/capture.json',
                        '10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98'))
    groups, splits = defaultdict(Counter), defaultdict(Counter)
    refs = ((name, i, p, pts) for name, group in inventory(base) if name != 'S408'
            for i, (p, pts, _, _) in enumerate(group))
    for row, (name, i, p, pts) in zip(rows, refs, strict=True):
        require(row['pcm'] == p['pcm'], 'pairing')
        state = row['state']
        groups[name][state] += 1
        if state != 'absent':
            require('choice' not in row, 'bypass')
            continue
        result = assess(row, pts)
        groups[name].update(result)
        if name == 'S356':
            trace = traces[i]
            require(trace['pcm'] == p['pcm'], 'S421 identity')
            a = attribute(p, pts, trace)
            require(row['first'] == trace['candidates'][0]['tempo'], 'native')
            key = 'good' if a['first'] == 'correct' else 'miss' if a['access'] else 'outside'
            splits[key].update(result)
    require([splits[k]['vote_absent']+sum(v for n, v in splits[k].items()
             if n.startswith('selected_')) for k in ('good', 'miss', 'outside')] == [14, 3, 30],
            'S356 split')
    return dict(passed=passed(groups), groups=groups, splits=splits)


if __name__ == '__main__':
    rows = json.loads(bound(Path('choices.json'), sys.argv[2]))
    report = score(Path(sys.argv[1]), rows)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False)
