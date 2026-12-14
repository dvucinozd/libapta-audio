# SPDX-License-Identifier: Apache-2.0
"""Paired comparison using unchanged S390 and S393 graders."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s390_score import evaluate_set, gate
from apta_s393_score import evaluate, stability, TARGETS


def updated(records):
    return [dict(r, **r['revised']) for r in records]


def flips(rows, key):
    series = [{r['target']: r[key] for r in rows if r['source'] == src}
              for src in {r['source'] for r in rows}]
    return Counter(stability(s) for s in series)


def compare(old, new, speed):
    passed = True
    correct, missing = ('full', 'missing') if speed else ('correct', 'absent')
    for key in ('paired', 'joint'):
        changes = Counter((a[key], b[key]) for a, b in zip(old, new, strict=True)
                          if speed or a['before'] == 'absent')
        print(key, changes)
        if any((a == correct and b != correct) or b not in (correct, missing)
               for a, b in changes):
            passed = False
        if speed:
            before, after = flips(old, key), flips(new, key)
            print('stability', before, after)
            print('by speed', [(t, Counter(r[key] for r in new if r['target'] == t))
                               for t in TARGETS])
            if (after['flip'] >= before['flip'] or
                    sum(r[key] == missing for r in new) >
                    sum(r[key] == missing for r in old)):
                passed = False
        else:
            require(all(a['before'] == b['before'] and
                        (a['before'] == 'absent' or a[key] == b[key] == a['before'])
                        for a, b in zip(old, new, strict=True)), 'bypass')
            for group in ('slow', 'fast', 'excluded'):
                print(group, Counter(r[key] for r in new if r['before'] == 'absent'
                                     and (r['group'] if r['matched'] else 'excluded') == group))
    return passed and (speed or gate(new))


def score(base, folder, data):
    variants, dev, transfer = data
    manifest = json.loads(bound(folder/'manifest.json',
                          'beb28d9f7572c437c2e7ecef9b91701bc06c66cbf25cd02d0f91706a6f9ead5f'))
    refs = json.loads(bound(folder/'scores.json',
                      '0502231c7cfd00aa9823365bb3bc6123c1ed917f810a09e80165c623584c6f2b'))
    old = evaluate(variants, manifest, refs)
    require(old == json.loads(bound(base/'s393-20261214/scores.json',
            '5e168bb6dd0b3b7abbe967a018be1649bdaa9fee41fb647d59be9c1969f9f619')), 'S393')
    new = evaluate(updated(variants), manifest, refs)
    print('speed pass', compare(old, new, True))
    results = [new]
    prior = json.loads(bound(base/'s390-20261214/scores.json',
                       'd7df17089d2224325976b1c61e82f7a65980cab365e0d041d1acb81a524cd319'))
    for i, records in enumerate((dev, transfer)):
        source = base/('s387-20261214' if i == 0 else 's390-20261214')
        old = evaluate_set(records, source, i == 0)
        require(old == prior[i], 'S390')
        new = evaluate_set(updated(records), source, i == 0)
        print(source.name, 'pass', compare(old, new, False))
        results.append(new)
    return results


if __name__ == '__main__':
    data = json.loads(bound(Path('capture.json'), sys.argv[3]))
    results = score(Path(sys.argv[1]), Path(sys.argv[2]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
