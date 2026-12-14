# SPDX-License-Identifier: Apache-2.0
"""Timing diagnostics for frozen local peak evidence."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound, packages
from apta_s400_changes import near, records
from apta_s400_score import chart, evaluate
from apta_s401_local import LENGTHS, flagged


def timing(spans, seconds, rows, flags):
    totals = Counter()
    for a, b, rate in spans:
        totals[rate] += b-a
    dominant = max(totals, key=totals.get)
    counts = Counter()
    for i, row in enumerate(rows):
        center = 1000*i + seconds*500
        ref = next((v for a, b, v in spans if a <= center < b), None)
        if ref is None:
            counts['uncovered'] += 1
        elif not near(dominant, ref):
            counts['changed'] += 1
            counts['hit'] += int(any(near(v, ref) for v in row))
            counts['overlap'] += int(i in flags)
        else:
            counts['elsewhere'] += int(i in flags)
    return dict(counts)


def score(base, capture):
    data, prior = records(base)
    folder = base/'s400-20261214'
    decisions = json.loads(bound(folder/'capture.json',
                           '6bebdc35b4d20f1939e3906877a2a8a3c8f2555b46fd9f2ed32d5f5ae5508bae'))
    expected = json.loads(bound(folder/'scores.json',
                          '4bab477ec73ec335c8162531e61c60800e8923a2084da683808138cc18bf25bf'))
    require(evaluate(base, decisions) == expected, 'S400 replay')
    spans = {}
    for (_, z, names), p, r in zip(packages(base/'s386-20261214'), data[0],
                                    expected[0], strict=True):
        if r.get('status') == 'variable':
            spans[p['pcm']] = chart(z.read(names[1]), names[0], r['duration'])[1]
    require(set(capture) == {p['pcm'] for p, r in zip(sum(data, []), sum(expected, []),
            strict=True) if 'status' in r}, 'subset')
    output = {}
    for s in LENGTHS:
        results = []
        for p, vote, r in zip(sum(data, []), sum(prior, []), sum(expected, []), strict=True):
            key = p['pcm']
            if key not in capture:
                require(not vote.get('bpm'), 'unprocessed addition')
                continue
            probe = capture[key][str(s)]
            rows, flags = probe['peaks'], probe['flagged']
            require(len(rows) == int(r['duration']//1000)-s+1 and
                    flags == flagged(rows, vote['bpm'] or p['rates'][0]), 'window replay')
            row = dict(status=r['status'], before=r['before'], veto=bool(flags))
            if key in spans:
                row.update(timing(spans[key], s, rows, flags))
            results.append(row)
        counts = Counter((r['before'], r['veto']) for r in results)
        passed = counts['correct', False] == 10 and any(
            r['before'] == 'unknown' and r['overlap'] for r in results)
        print(s, counts, 'aligned', sum(bool(r.get('overlap')) for r in results),
              'passes screen', passed)
        output[str(s)] = results
    return output


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = score(Path(sys.argv[1]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
