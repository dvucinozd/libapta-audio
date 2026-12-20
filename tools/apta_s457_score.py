# SPDX-License-Identifier: Apache-2.0
"""Paired recurrence on frozen S456 slots and omitted reference peaks."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s454_pulse import PEAKS, hits, inventory
from apta_s456_rank import INPUT, score, separate
from apta_s457_halves import recurring

LISTS = 'cbc31d3a58375f19c8896ae4e6d7af1a4a0827657909ef9509139ad4cc9aa91f'
REPORT = '0c591124e08c4bf269dc22a7a97cc7916bccf09670727e0c6c8c319da4cb3df0'


def compare(target, rivals, halves):
    ref = recurring(target, halves)
    other = [recurring(k, halves) for k in rivals]
    require(len(other) == 2, 'two comparisons')
    counts = Counter(clips=1, reference=int(ref), alone=int(ref and not any(other)),
                     beats_one_or_more=int(ref and not all(other)))
    for i, flag in enumerate(other, 1):
        outcome = 'win' if ref > flag else 'loss' if ref < flag else 'tie'
        counts[outcome] += 1
        counts[f'rival_{i}_{outcome}'] += 1
        counts[f'rival_{i}_recurrent'] += int(flag)
    return counts


def classify(r, vector, kept, halves):
    bpm = r['bpm']
    require(len(kept) == 3, 'S456 slots')
    for i, k in enumerate(kept):
        if hits([k], bpm):
            return ('first' if i == 0 else 'extra'), compare(k, kept[:i]+kept[i+1:], halves)
    raw = [k for k in vector['raw']['peaks'] if hits([k], bpm)]
    if not raw or hits(r['peaks'], bpm):
        return 'other_miss', Counter(clips=1)
    eligible = [k for k in raw if separate(k, kept)]
    if not eligible:
        return 'overlap', Counter(clips=1)
    weights = vector['strength']['values']

    def order(k):
        return -weights[k-19], k

    target = min(eligible, key=order)
    require(all(order(k) < order(target) for k in kept[1:]), 'ranking')
    return 'budget', compare(target, kept[1:], halves)


def verdict(groups):
    return 'advance' if all(groups[m]['budget']['win'] > groups[m]['budget']['loss']
                            for m in '34') else 'close'


def evaluate(base, halves):
    vectors = json.loads(bound(base/'s455-20261220/vectors.json', INPUT))
    lists = json.loads(bound(base/'s456-20261220/a.json', LISTS))
    archive = json.loads(bound(base/'s453-20261220/a.json', PEAKS))
    old = score(base, vectors, archive, lists)
    require(sha((json.dumps(old, sort_keys=True, indent=2)+'\n').encode()) == REPORT, 'S456 parity')
    groups = {m: defaultdict(Counter) for m in '34'}
    excluded = Counter()
    for r, v, item, row in zip(inventory(base), vectors, lists, halves, strict=True):
        require(row['pcm'] == item['pcm'] and len(row['halves']) == 2, 'half identity')
        m = str(r['meter'])
        if m not in groups or not r['supported']:
            excluded['unknown' if m not in groups else 'unsupported_'+m] += 1
            continue
        key, counts = classify(r, v, item['kept'], row['halves'])
        groups[m][key].update(counts)
    require(excluded == old['excluded'], 'exclusions')
    for m, g in groups.items():
        prev = old['groups'][m]
        require([g[k]['clips'] for k in ('budget', 'overlap', 'first', 'extra')] ==
                [prev['raw_budget'], prev['raw_overlap'], prev['rank_1'],
                 prev['covered']-prev['rank_1']] and
                sum(c['clips'] for c in g.values()) == prev['count'], 'S456 groups')
    return dict(groups=groups, decision=verdict(groups), excluded=excluded,
                unavailable_halves=sum(h is None for r in halves for h in r['halves']))


if __name__ == '__main__':
    rows = json.loads(bound(Path('halves.json'), sys.argv[2]))
    data = evaluate(Path(sys.argv[1]), rows)
    with Path(sys.argv[3]).open('x') as out:
        json.dump(data, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
