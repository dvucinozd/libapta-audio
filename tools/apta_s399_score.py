# SPDX-License-Identifier: Apache-2.0
"""Use the S398 first-hit index to grade distinct candidates."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s398_score import score
from apta_s399_consensus import inputs, route


def assess(p, grade, decision):
    require(decision == route(p), 'decision replay')
    if grade['prior']:
        require(decision['raw'] == p['raw'], 'bypass')
        return 'prior', 0
    if not decision['bpm']:
        return 'absent', 0
    i = p['rates'].index(decision['bpm']) + 1
    # S398 rates are separated by >=5%, so at most one can match at 1%.
    return ('unknown' if grade['hit'] == 'unknown' else
            'correct' if grade['hit'] == str(i) else 'wrong'), i


if __name__ == '__main__':
    base = Path(sys.argv[1])
    folder = base/'s398-20261214'
    data = inputs(folder)
    decisions = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    baseline = json.loads(bound(folder/'scores.json',
                          'f0a60c454167631bbcc7cc924aa28613bbb3f5ae3fd73e74bf79191174a9322b'))
    require(list(score(base, data)) == baseline, 'reference replay')
    results = []
    for group, grades, votes in zip(data, baseline, decisions, strict=True):
        rows = [assess(p, g, d) for p, g, d in zip(group, grades, votes, strict=True)]
        counts = Counter(k for k, _ in rows)
        print(Counter(rows), 'pass', counts['correct'] > 0 and not counts['wrong']
              and not counts['unknown'])
        results.append(rows)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
