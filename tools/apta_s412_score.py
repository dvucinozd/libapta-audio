# SPDX-License-Identifier: Apache-2.0
"""Corroboration only. Preserve the frozen S411 chart grades."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require, verify
from apta_s341_audit import delivery
from apta_s370_phase import frozen
from apta_s379_score import rate, verdict
from apta_s386_capture import bound
from apta_s410_score import references
from apta_s411_score import score as replay
from apta_s412_models import archived, WEIGHTS


def support(rates, proposed, chart):
    require(len(rates) == 2 and proposed > 0, 'clock inputs')
    if chart is None:
        if None in rates:
            return 'unsupported'
        return 'proposal' if verdict(rates, proposed, proposed) == 'both' else 'no consensus'
    return {'DAT': 'chart', 'APTA': 'proposal', 'neither or split': 'no consensus',
            'both': 'both', 'unsupported': 'unsupported'}[verdict(rates, proposed, chart)]


def score(base, digest):
    verify(base)
    cases = frozen(Path.cwd(), digest, 34)
    bound(Path('events/weights.json'), WEIGHTS)
    require(len({c['pcm'] for c in cases}) == 34, 'duplicate')
    data = archived(base)
    old = json.loads(bound(base/'s411-20261214/scores.json',
                     'cd04720bf18d75928769f6d915abf3a51cfb6c2308587595040221dc482d3bad'))
    require(replay(base, data) == old, 'S411 changed')
    selected = ((p, s['outcome'], ref) for p, s, ref in zip(data, old, references(base),
                strict=True) if s['outcome'] not in ('absent', 'prior'))
    rows = []
    for case, (p, group, (pcm, n, chart, _, _)) in zip(cases, selected, strict=True):
        require(case['pcm'] == p['pcm'] == pcm and (chart is None) == (group == 'unknown'),
                'pairing')
        proposed = delivery(p['raw']).bpm_x100/100
        rates = [rate(case[k][0], n/48000) for k in ('beat_this', 'madmom')]
        rows.append(dict(group=group, rates=rates, result=support(rates, proposed, chart)))
    require(Counter(r['group'] for r in rows) == dict(correct=22, half=8, double=2, unknown=2),
            'cohort')
    return rows


if __name__ == '__main__':
    rows = score(Path(sys.argv[1]), sys.argv[2])
    print(Counter((r['group'], r['result']) for r in rows))
    with Path(sys.argv[3]).open('x') as out:
        json.dump(rows, out, allow_nan=False)
