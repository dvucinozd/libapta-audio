# SPDX-License-Identifier: Apache-2.0
"""Score frozen shadow rates. Never use reference clocks for selection."""
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import statistics
import sys

import numpy as np

from apta_s341 import require, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s386_score import grade
from apta_s420_audit import inventory
from apta_s422_score import accepts, quarters
from apta_s423_capture import inputs
from apta_s424_capture import archived


def clocks(base, path):
    for name, group in inventory(base):
        for p, pts, _, _ in group:
            yield name, p['pcm'], pts
    bound(path, 'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8')
    with path.open() as f:
        refs = {r['track']: float(r['beat_period_frames']) for r in csv.DictReader(f)}
    for _, old in inputs(base):
        frames = refs[old['key']]
        require(math.isfinite(frames) and frames > 0, 'period')
        yield 'DJ', None, [(0, frames/48, 4)]


def replay(rates, first):
    if accepts(rates):
        return first
    if not all(rates):
        return 0
    v = list(map(np.float32, rates))
    mean = sum(v, np.float32(0))*np.float32(.25)
    if 40 <= mean <= 300 and max(v)-min(v) <= np.float32(.01)*mean:
        return int(mean*np.float32(1000)+np.float32(.5))
    return 0


def parse(old, lines):
    expected = quarters(old['lines'])
    require(len(lines) == 5*len(expected), 'quarter coverage')
    if not lines:
        return []
    first, = [int(s.split()[-1]) for s in old['lines'] if s.startswith('frequency false ')]
    result = []
    for m in range(4):
        rates, energy, work = [], [], []
        for q in range(4):
            kind, mode, index, ratio, value, count = lines[5*m+q].split()
            require((kind, int(mode), int(index)) == ('shadow', m, q), 'order')
            rates.append(float(value))
            energy.append(float(ratio))
            work.append(int(count))
        require(all(math.isfinite(x) and x >= 0 for x in rates+energy+work), 'domain')
        tempo = replay(rates, first)
        require(lines[5*m+4] == f'candidate {m} {tempo}', 'candidate')
        out = (tempo+5)//10
        if not m:
            require(np.array_equal(np.float32(rates), np.float32(expected)), 'rates')
            require(out == delivery(old['raw']).bpm_x100, 'global output')
        else:
            require(work == result[0]['work'], 'search')
        result.append(dict(value=out, first=first/1000, rates=rates, energy=energy, work=work))
    return result


def outcome(before, after, pts):
    if before:
        return 'kept' if before == after else ('changed' if after else 'lost')
    return grade(after, pts)


def passed(groups):
    return (any(c['correct'] for name, c in groups.items() if name != 'S356')
            and all(not (set(c)-{'absent', 'kept', 'correct'}) for c in groups.values()))


def summary(values):
    return [len(values), statistics.median(values), max(values)]


def score(base, capture, labels):
    verify(base)
    rows = []
    for old, line in zip(archived(base), capture.splitlines(), strict=True):
        key, shadow = json.loads(line)
        require(old['pcm'] == key, 'archive key')
        rows.append((old, parse(old, shadow)))
    require(len({o['pcm'] for o, _ in rows}) == len(rows) == 461, 'inventory')
    reports = []
    refs = list(clocks(base, labels))
    for mode in range(4):
        groups = defaultdict(Counter)
        metrics = defaultdict(list)
        for (old, variants), (name, pcm, pts) in zip(rows, refs, strict=True):
            require(old['pcm'] == pcm if pcm else not old['duplicate'], 'reference')
            before = delivery(old['raw']).bpm_x100
            # The proposed path only runs on original S341 abstentions.
            after = before
            if variants and old['state'] != 'prior':
                v = variants[mode]
                after = v['value']
                rates = [x for x in v['rates'] if x]
                group = 'gains' if before else name
                metrics[group+'_energy'].extend(v['energy'])
                metrics[group+'_support'].append(len(rates))
                metrics[group+'_bins'].append(sum(v['work']))
                if pts:
                    ref = 60000/pts[0][1]
                    metrics[group+'_first'].append(abs(v['first']-ref))
                    if rates:
                        avg = statistics.mean(rates)
                        metrics[group+'_mean'].append(abs(avg-ref))
                        metrics[group+'_paired_first'].append(abs(v['first']-ref))
                        metrics[group+'_period_ms'].extend(abs(60000/x-60000/ref) for x in rates)
                    if after:
                        metrics[group+'_published'].append(abs(after/100-ref))
            groups[name][outcome(before, after, pts)] += 1
        reports.append(dict(groups=groups, passed=passed(groups),
                            metrics={k: summary(v) for k, v in metrics.items()}))
    return reports


if __name__ == '__main__':
    data = bound(Path('capture.jsonl'), sys.argv[2])
    report = score(Path(sys.argv[1]), data, Path(sys.argv[3]))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False)
