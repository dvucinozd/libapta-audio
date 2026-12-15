# SPDX-License-Identifier: Apache-2.0
"""Evaluate frozen local votes against unchanged chart clocks."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s410_score import references
from apta_s411_score import classify
from apta_s414_score import evaluate
from apta_s415_votes import capture, LEVELS, MODELS


def impact(choice, value, bpm):
    if choice == 'abstain':
        return 'abstain'
    if bpm is None:
        return 'unverified'
    before = classify(value, bpm) == 'correct'
    after = classify(value*LEVELS[choice], bpm) == 'correct'
    return ('kept' if before else 'fix') if after else ('lost' if before else 'wrong')


def passes(counts):
    return counts['fix'] > 0 and not any(counts[k] for k in ('lost', 'wrong', 'unverified'))


def score(base, rows):
    require(capture(base) == rows, 'vote replay')
    folder = base/'s414-20261215'
    windows = json.loads(bound(folder/'capture.json',
                         'd9ed75afedf70e076da936e329f332bb34e8750c95a1dab39793bf4b0f8518d7'))
    require(evaluate(base, windows) == json.loads(bound(folder/'score.json',
            'a7200ee68b4aeeaa9fa6e183092c82540de36b65740d4902bd6555c363d7fee4')), 'S414')
    old = json.loads(Path('score.json').read_bytes())
    refs = {key: bpm for key, _, bpm, _, _ in references(base)}
    require(len(refs) == 197, 'references')
    groups = {}
    for p, w, prior in zip(rows, windows, old, strict=True):
        bpm = refs[p['pcm']]
        group = prior['group']
        require(p['pcm'] == w['pcm'] and classify(p['value'], bpm) == group, 'pairing')
        flag = 'switch' if any(s['kind'] == 'switch' for s in w['spans']) else 'control'
        outcome = impact(p['decision'], p['value'], bpm)
        for key in ('all', group, flag, group+' '+flag):
            g = groups.setdefault(key, {})
            for name, votes in zip((*MODELS, 'joint'), (*p['votes'], p['paired']), strict=True):
                g.setdefault(name, Counter()).update(votes)
            g.setdefault('choice', Counter())[p['decision']] += 1
            g.setdefault('impact', Counter())[outcome] += 1
    return dict(groups=groups, passed=passes(groups['all']['impact']))


if __name__ == '__main__':
    rows = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), rows)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, sort_keys=True, allow_nan=False)
