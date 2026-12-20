# SPDX-License-Identifier: Apache-2.0
"""Score frozen S455 peaks against S454 timing references."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s454_pulse import PEAKS, hits, inventory, report

S454 = '0f6a31acbfab4a674af56afda07e2d431b9c3c582db9ae7c8964b976fbdf018a'


def lobe(values, lag):
    i = lag-19
    require(0 <= i < len(values), 'peak index')
    end = i
    while end+1 < len(values) and values[end+1] == values[i]:
        end += 1
    left, right = i, end
    while left and values[left-1] < values[left]:
        left -= 1
    while right+1 < len(values) and values[right+1] < values[right]:
        right += 1
    if 0 < left < i:
        left += 1
    if end < right < len(values)-1:
        right -= 1
    return range(left+19, right+20)


def classify(raw, weighted, bpm):
    matches = [k for k in raw['peaks'] if hits([k], bpm)]
    if hits(weighted, bpm):
        return 'both' if matches else 'weighted_only'
    if not matches:
        return 'neither'
    region = lobe(raw['values'], matches[0])
    return 'displaced' if any(k in region for k in weighted) else 'suppressed'


def audit(base, rows):
    previous = json.dumps(report(base), sort_keys=True, indent=2, allow_nan=False)+'\n'
    require(sha(previous.encode()) == S454, 'S454 report')
    archive = json.loads(bound(base/'s453-20261220/a.json', PEAKS))
    groups = defaultdict(Counter)
    sources = defaultdict(Counter)
    excluded = Counter()
    for r, item, old in zip(inventory(base), rows, archive[:740], strict=True):
        require(item['pcm'] == old['pcm'] and item['strength']['peaks'] == r['peaks'],
                'S453 identity')
        m = r['meter']
        if m not in (3, 4):
            excluded['unknown'] += 1
            continue
        if not r['supported']:
            excluded[f'unsupported_{m}'] += 1
            continue
        raw = item['raw']
        state = classify(raw, r['peaks'], r['bpm'])
        miss = not hits(r['peaks'], r['bpm'])
        winner = hits(raw['peaks'][:1], r['bpm'])
        for counts in (groups[str(m)], sources[f"{r['source']}_{m}"]):
            counts.update({state: 1}, count=1, missed=int(miss), raw_winner=int(winner),
                          raw_winner_on_miss=int(miss and winner),
                          raw_only=int(state in ('displaced', 'suppressed')))
    require(excluded['unknown'] == 25 and [groups[m]['missed'] for m in '34'] == [16, 107],
            'S454 counts')
    n = groups['3']['raw_only']
    return dict(groups=groups, sources=sources, excluded=excluded,
                direction='onsets' if n < 8 else 'locations' if n > 8 else 'inconclusive')


if __name__ == '__main__':
    data = json.loads(bound(Path('vectors.json'), sys.argv[2]))
    result = audit(Path(sys.argv[1]), data)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
