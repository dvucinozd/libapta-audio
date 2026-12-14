# SPDX-License-Identifier: Apache-2.0
"""Retrospective aggregates only. Do not use as a tempo selector."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade, reference
from apta_s399_consensus import choose
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s405_score import clocks


def near(value, ref):
    return abs(value-ref) <= .01*ref


def report(base, data, scores):
    branches, evidence, ratios, stages = (Counter() for _ in range(4))
    for p, r in zip(data['prior'], scores['prior'], strict=True):
        if r['branch'] == 'grid':
            continue
        label = r['label'] if r['label'] in ('correct', 'unknown') else 'disputed'
        branches[r['branch'], label] += 1
        if label != 'disputed':
            continue
        evidence[r['evidence']] += 1
        ratios[next((f'{n}/{m}' for n, m in [(2, 3), (3, 4), (4, 3)]
                     if near(r['ratio'], n/m)), 'other')] += 1
        lag, first = p['lines'][:2]
        require(lag.startswith('lag ') and first.startswith('frequency false '), 'trace')
        native = delivery(p['raw']).bpm_x100/100
        target = native/r['ratio']
        fundamental = float(first.split()[2])/1000
        stages[near(5625/int(lag.split()[1]), target), near(fundamental, target),
               near(fundamental, native)] += 1
    print('tempo only', branches, evidence, ratios)
    print('lag and fundamental match reference, fundamental matches native', stages)

    refs = ((key, ref) for p, key, ref in clocks(base, original(base))
            if decision(p)[0] == 'proposal')
    failures, crossed, delta, changes = (Counter() for _ in range(4))
    for (a, b), r, (key, ref) in zip(data['pairs'], scores['pairs'], refs, strict=True):
        if r['label'] != 'correct' or r['same']:
            continue
        if r['state'] != 'absent':
            value = delivery(b['raw']).bpm_x100 or b['vote']['winner']
            ok = (near(value, ref) if key == 'DAT' else
                  grade(value, reference(*ref, b['n']/48)[1]) == 'correct')
            changes[r['state'], ok] += 1
            continue
        failures[tuple(r['reasons']), r['rank'], r['first_failed']+1,
                 r['same_winner'], r['shortfall'], r['overlap']] += 1
        delta.update(r['delta'])
        x, y = a['rates'], b['rates']
        crossed[bool(r['old_candidates']), bool(r['old_windows']),
                bool(choose(b['windows'], x[:1]+y[1:])),
                bool(choose(b['windows'], y[:1]+x[1:]))] += 1
    print('reasons, rank, quarter, winner retained, deficit, overlap', failures)
    print('old candidates, old windows, old top only, old rivals only', crossed)
    print('first peak delta', delta, 'other changed routes within tolerance', changes)


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'),
                      '68e3b9178192ae68bb5eab807c932a68587c3016e4b42bfdd129040ff05990d6'))
    scores = json.loads(bound(Path('scores.json'),
                        '5aa706f6ba04b8e4cf70d2b2eeb57a93c7ef3a288bcbabda07f816c971daf2e5'))
    report(Path(sys.argv[1]), data, scores)
