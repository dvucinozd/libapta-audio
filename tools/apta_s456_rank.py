# SPDX-License-Identifier: Apache-2.0
"""Freeze raw peak locations ranked by S341 weighted strength, then grade."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s453_peaks import select
from apta_s454_pulse import PEAKS, inventory, hits
from apta_s455_score import audit

INPUT = '9c3a4997113c7c55c32dc18c077027538b9781be575de512e8712b4401f55837'
REPORT = '23087d07293c8df38d4c801457562d4f298805d88e0f61594d598598133f23ad'


def separate(lag, kept):
    return all(39*max(lag, k) > 41*min(lag, k) for k in kept)


def rank(winner, peaks, weights):
    kept = [winner]
    for k in sorted(peaks, key=lambda k: (-weights[k-19], k)):
        if separate(k, kept):
            kept.append(k)
            if len(kept) == 3:
                break
    return kept


def capture(rows, archive):
    result = []
    require(len(rows) == 740, 'clip count')
    for item, old in zip(rows, archive[:740], strict=True):
        for key in ('raw', 'strength'):
            scores = item[key]['values']
            require(len(scores) == 122, 'lag range')
            selected = select(scores)
            require(selected['peaks'] == item[key]['peaks'], 'S455 peaks')
            if key == 'strength':
                require(selected['kept'] == old['kept'] and selected['peaks'] == old['peaks']
                        and old['pcm'] == item['pcm'] and old['kept'], 'S453 identity')
        kept = rank(old['kept'][0], item['raw']['peaks'], item['strength']['values'])
        result.append(dict(pcm=item['pcm'], kept=kept))
    return result


def reason(raw_hits, kept):
    if not raw_hits:
        return 'absent'
    if any(separate(k, kept) for k in raw_hits):
        require(len(kept) == 3, 'unfilled slot')
        return 'budget'
    return 'overlap'


def grade(bpm, old, weighted, raw, kept):
    require(old[0] == kept[0], 'first candidate')
    before = hits(old, bpm)
    idx = next((i for i, k in enumerate(kept, 1) if hits([k], bpm)), 0)
    raw_hits = [k for k in raw if hits([k], bpm)]
    c = Counter(count=1, baseline=int(before), covered=int(bool(idx)), full=int(len(kept) == 3),
                gain=int(not before and idx > 0), loss=int(before and not idx))
    c[f'rank_{idx}' if idx else 'miss'] += 1
    if before and not idx:
        c['loss_'+reason(raw_hits, kept)] += 1
    if raw_hits and not hits(weighted, bpm):
        c['raw_only'] += 1
        c['raw_recovered' if idx else 'raw_'+reason(raw_hits, kept)] += 1
    return c


def decision(groups):
    return 'advance' if groups['3']['raw_recovered'] >= 7 and not any(
        c['loss'] for c in groups.values()) else 'reject'


def score(base, rows, archive, items):
    require(capture(rows, archive) == items, 'frozen selection')
    prev = json.dumps(audit(base, rows), sort_keys=True, indent=2, allow_nan=False)+'\n'
    require(sha(prev.encode()) == REPORT, 'S455 report')
    groups = defaultdict(Counter)
    sources = defaultdict(Counter)
    excluded = Counter()
    for r, row, old, item in zip(inventory(base), rows, archive[:740], items, strict=True):
        m = str(r['meter'])
        if m not in ('3', '4') or not r['supported']:
            excluded['unknown' if m not in ('3', '4') else 'unsupported_'+m] += 1
            continue
        c = grade(r['bpm'], old['kept'], old['peaks'], row['raw']['peaks'], item['kept'])
        groups[m].update(c)
        sources[r['source']+'_'+m].update(c)
    require([(groups[m]['count'], groups[m]['raw_only']) for m in '34'] ==
            [(26, 13), (537, 91)], 'support')
    return dict(groups=groups, sources=sources, excluded=excluded, decision=decision(groups))


if __name__ == '__main__':
    root, out = map(Path, sys.argv[1:3])
    vectors = json.loads(bound(root/'s455-20261220/vectors.json', INPUT))
    peaks = json.loads(bound(root/'s453-20261220/a.json', PEAKS))
    if len(sys.argv) == 3:
        result = capture(vectors, peaks)
    else:
        path, digest = sys.argv[3:]
        result = score(root, vectors, peaks, json.loads(bound(Path(path), digest)))
    with out.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')
