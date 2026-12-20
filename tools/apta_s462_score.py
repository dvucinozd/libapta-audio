# SPDX-License-Identifier: Apache-2.0
"""Pair S461 residuals, stratifying by historical grid grade after capture."""
from collections import Counter, defaultdict
import csv
import io
from itertools import islice
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s429_score import assess
from apta_s446_score import references
from apta_s461_phase import metrics, pairs
from apta_s462_capture import population

LABELS = 'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8'
EXPECTED = dict(passing=43, failed=5, bpm_only=4, abstained=5)


def classify(g):
    if g['grid']:
        return 'passing' if g['passed'] else 'failed'
    return 'bpm_only' if g['bpm'] else 'abstained'


def compare(windows):
    _, adjacent = pairs(windows, 1)
    excluded, records = pairs(windows, 4)
    m = metrics(records)
    delta = m['gains']-m['losses']
    direction = ('unavailable' if not records else 'better' if delta > 0 else
                 'worse' if delta < 0 else 'equal')
    counts = Counter(tracks=1, windows=len(windows), candidates=len(windows)-4,
                     missing_windows=sum(w['path'] is None for w in windows),
                     adjacent=len(adjacent), changed=int(bool(m['gains'] or m['losses'])))
    counts.update(excluded)
    counts[direction] += 1
    return counts, records


def aggregate(tracks):
    counts = Counter()
    records = []
    for c, rs in tracks:
        counts.update(c)
        records.extend(rs)
    require(counts['candidates'] == len(records)+counts['missing_inside']+
            counts['unsupported_endpoint'], 'coverage')
    result = dict(counts=counts, overall=metrics(records))
    for k, field in [('strong', 'strong'), ('weak_interior', 'strong'),
                     ('ambiguous', 'ambiguous'), ('clear', 'ambiguous')]:
        result[k] = metrics([r for r in records if r[field] == (k == field)])
    return result


def verdict(passing, other):
    m = other['overall']
    return 'investigate' if (m['gains'] > m['losses'] and not other['counts']['worse']
                             and not passing['overall']['losses']) else 'close'


def evaluate(base, labels, rows):
    dj, controls = population(base)
    lookup = {r['track']: r for r in csv.DictReader(io.StringIO(bound(labels, LABELS).decode()))}
    stream = iter(rows)
    groups = defaultdict(list)
    private = []
    for source, frozen, ref, args in islice(references(base, lookup, dj), 59):
        grade = assess(delivery(frozen['raw']), ref, *args)
        group = classify(grade)
        require(source == 'dj' and grade['bpm'] == grade['match'], 'S446 rate')
        if frozen['pcm'] in controls:
            require(group == 'passing', 'S460 control')
            continue
        row = next(stream)
        require(row['pcm'] == frozen['pcm'], 'order')
        c, records = compare(row['windows'])
        groups[group].append((c, records))
        private.append(dict(group=group, pcm=row['pcm'], counts=c, overall=metrics(records)))
    require(next(stream, None) is None and {k: len(v) for k, v in groups.items()} == EXPECTED,
            'S446 partition')
    result = {k: aggregate(v) for k, v in groups.items()}
    result['all'] = aggregate([t for v in groups.values() for t in v])
    result['nonpassing'] = aggregate([t for k, v in groups.items() if k != 'passing' for t in v])
    result['decision'] = verdict(result['passing'], result['nonpassing'])
    return result, private


if __name__ == '__main__':
    base, labels, digest, prefix = sys.argv[1:]
    rows = json.loads(bound(Path('windows.json'), digest))
    public, private = evaluate(Path(base), Path(labels), rows)
    for suffix, data in [('.json', public), ('-private.json', private)]:
        with Path(prefix+suffix).open('x') as out:
            json.dump(data, out, sort_keys=True, indent=2, allow_nan=False)
            out.write('\n')
