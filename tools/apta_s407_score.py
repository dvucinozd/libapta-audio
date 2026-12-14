# SPDX-License-Identifier: Apache-2.0
"""Read references only after freezing S407 power decisions."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s386_score import reference
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s405_score import clocks
from apta_s406_capture import previous
from apta_s406_score import score
from apta_s407_capture import baseline, select


def evaluate(base, data):
    native = baseline(base)
    prior = json.loads(bound(base/'s406-20261214/scores.json',
                       'cd1b2938493da4191efa26cc7a19f6826b745b399c3234b340ee847dbf3ea3ed'))
    require(score(base, native) == prior, 'S406 grades')
    refs = ((name, value) for p, name, value in clocks(base, original(base))
            if decision(p)[0] == 'prior')
    rows = []
    for p, old, r, trace, (name, ref) in zip(data, native, prior, previous(base), refs,
                                            strict=True):
        candidates = p['candidates']
        require(p['native'] == old and all(p[k] == v for k, v in select(candidates).items())
                and p['change'] == (p['shadow'] if r['kind'] == 'tempo' else 0), 'decision')
        require([(c['lag'], c['tempo']) for c in candidates] ==
                [(s[0], s[-1]) for s in old['scans']], 'candidate binding')
        if name == 'DAT':
            bpm = ref/100
        else:
            _, pts = reference(*ref, trace['n']/48)
            bpm = 60000/pts[0][1] if pts else None
        hits = [i for i, c in enumerate(candidates, 1)
                if bpm and abs(c['tempo']-1000*bpm) <= 10*bpm]
        require((hits[0] if hits else 0) == r.get('hit', 0), 'reference replay')
        rows.append(dict(**r, change=p['change'], shadow=p['shadow'],
                         corrected=bool(p['change'] in hits),
                         strongest=p['winners'][0] in hits,
                         stable=any(candidates[i-1]['stable'] for i in hits),
                         unanimous=any(p['winners'] == [i]*5 for i in hits)))
    return rows


def passes(rows):
    return (any(r['dual'] and r['corrected'] for r in rows) and
            all(not r['change'] or (r['kind'] == 'tempo' and r['label'] == 'disputed'
                                    and r['corrected']) for r in rows))


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = evaluate(Path(sys.argv[1]), data)
    print(Counter((r['kind'], r['label'], bool(r['shadow']), r['corrected']) for r in results))
    print('pass', passes(results))
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, allow_nan=False)
