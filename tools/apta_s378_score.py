# SPDX-License-Identifier: Apache-2.0
"""Paired scoring of S378 vetoes using S374 windows and original references."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s374_tempo import HASHES
from apta_s375_score import references, scaled
from apta_s377_stability import previous
from apta_s378_flanks import frozen, runs, vetoes


def apply_vetoes(path, proposal, records):
    result = list(path)
    for (i, j), record in zip(runs(path), records, strict=True):
        require((i, j) == (record['start'], record['stop']), 'wrong gap')
        neighbors = [path[i-1] if i else None, path[j] if j < len(path) else None]
        require(record['veto'] == vetoes(record['sides'], neighbors, proposal['median']),
                'changed decision')
        if not record['veto']:
            result[i:j] = proposal['out'][i:j]
    return result


def score_gap(record, rates, truth, duration):
    start, stop = record['start'], record['stop']
    n = stop-start
    if truth is None:
        counts = Counter(unknown=n)
    else:
        mask = [None]*len(rates)
        mask[start:stop] = rates[start:stop]
        counts = Counter(scaled(mask, 1, truth, duration)['counts'])
        counts.pop('missing', None)
        counts['unknown'] = n-sum(counts.values())
        require(counts['unknown'] >= 0, 'gap size')
    return dict(veto=record['veto'], sides=sum(s is not None for s in record['sides']),
                counts=dict(counts))


def evaluate(base, path, digest):
    verify(base)
    data = path.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    saved = (base/'s377-20261214/scores.json').read_bytes()
    require(sha(saved) == '704d780f60026e49bf63caa66d9b9ed16814b1cd3447b97f1e6903ff72fa7daf',
            'S377 scores')
    prior = json.loads(saved)
    captures = json.loads(data)
    before, proposed = previous(base), frozen(base)
    rows = []
    pos = 0
    for name in (*HASHES, 'full'):
        for (r, truth), p, old in zip(references(base, name), proposed[name], before[name],
                                      strict=True):
            prev = prior[len(rows)]
            require(prev['name'] == name and r['pcm'] == p['pcm'] == old['pcm'], 'wrong pair')
            row = dict(name=name, status=prev['status'], gaps=[])
            rows.append(row)
            if delivery(r['raw']).bpm_x100:
                require(p == old == dict(pcm=r['pcm'], raw=r['raw']), 'changed bypass')
                continue
            duration = r['n']/48
            rates = p['out']
            require(prev['status'] == p['status'], 'status')
            if p['status'] == 'fill':
                cap = captures[pos]
                pos += 1
                require(cap['pcm'] == r['pcm'], 'order')
                rates = apply_vetoes(old['paths'], p, cap['runs'])
                row['gaps'] = [score_gap(rec, p['out'], truth, duration) for rec in cap['runs']]
            if truth is not None:
                for key, values in [('path', old['paths']), ('candidate', p['out'])]:
                    row[key] = scaled(values, 1, truth, duration)
                    require(row[key] == prev[key], 'score mismatch')
                row['filtered'] = scaled(rates, 1, truth, duration)
    require(pos == len(captures) == 26 and len(rows) == 191, 'coverage')
    return rows


def totals(gaps):
    return sum((Counter(g['counts']) for g in gaps), Counter())


def verdict(rows):
    known = [r for r in rows if 'filtered' in r]
    gained = sum(r['name'] == 'full' and r['filtered']['passed'] and
                 not r['path']['passed'] for r in known)
    lost = sum(r['path']['passed'] and not r['filtered']['passed'] for r in known)
    gaps = [g for r in rows for g in r['gaps']]
    added = totals([g for g in gaps if not g['veto']])
    wrong = sum(added.values())-added['ok']
    original = totals(gaps)
    require(original['half'] == 9 and original['double'] == 8, 'octave cohort')
    return dict(gained=gained, lost=lost, incorrect_or_unknown=wrong,
                passed=gained >= 1 and not (lost or wrong))


def report(rows):
    for name in (*HASHES, 'full', 'all'):
        group = [r for r in rows if name == 'all' or r['name'] == name]
        gaps = [g for r in group for g in r['gaps']]
        print(name, len(gaps), totals(gaps), 'kept', totals([g for g in gaps if not g['veto']]))
        print(Counter(tuple(r[k]['passed'] for k in ('path', 'candidate', 'filtered'))
                      for r in group if 'filtered' in r))
    for flag in ('edge', 'weak', 'rate', 'phase', 'alternating', 'subdivision'):
        subset = [g for g in gaps if flag in g['veto']]
        print(flag, len(subset), totals(subset))
    print(verdict(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = evaluate(args.base, args.capture, args.digest)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    report(records)
