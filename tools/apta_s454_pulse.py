# SPDX-License-Identifier: Apache-2.0
"""Reference-side pulse audit of spent S350 clips, using frozen S453 peaks."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from apta_s341 import read, require
from apta_s386_capture import bound
from apta_s431_capture import GROUPS

PEAKS = 'dd82f52202f6fbb94c9678df9b7be86b9395bd93cdf17b64dce38fec4d185e79'
TRUTH = [
    '94e19ac322b869ff8d4589e3756d7fade0929703ce61bf4424ca3511aa68daaf',
    '5608167f60c83f3d931285fc19e70a3bb3de641b84abcbe08d0a8a3c89dba7cb',
    '272e05ace136878c2a4680a66a98830ffade2c801990b0af39f06d51ebee57cb']
GRADES = [
    'deac235a49fd76dc88c08b5c44b7452049253f7ea5261932fea45eee875a673a',
    '98ff2ccd4aadc1827a5373020fbb1868a1713f3bb240a340d5dc20e545563980',
    'be0e1eba97ab91d81eecac9353e52e6ded374537ffde787137a2dc98bb31fdd7',
    '6ece904ab66ed9d57b611a4db438b43674bccc92d7107f764d6b2a44642351fb']
LAGS = range(19, 141)


def hits(peaks, bpm):
    return any(abs(bpm/(5625/k)-1) <= .025 for k in peaks)


def clock(t, n):
    b, d = [[x for x in t[key] if 0 <= x < n] for key in ('beat_frames', 'downbeat_frames')]
    require(len(b) >= 2 and b == sorted(set(b)) and d == sorted(set(d))
            and set(d) <= set(b), 'event order')
    m = t['meter_numerator']
    ordinals = [b.index(x) for x in d]
    bars = (len(d) >= 2 and t['meter_denominator'] == 4 and
            all(y-x == m for x, y in zip(ordinals, ordinals[1:])))
    complete = len(b) >= 16 and b[-1]-b[0] >= .8*n and len({4*x//n for x in b}) == 4
    quarters = [[] for _ in range(4)]
    for x, y in zip(b, b[1:]):
        quarters[2*(x+y)//n].append(y-x)
    gaps = sum(quarters, [])
    med = median(gaps)
    steady = sum(abs(v/med-1) <= .03 for v in gaps)/len(gaps) >= .8
    local = [median(q) for q in quarters if len(q) >= 2]
    stable = len(local) == 4 and all(abs(v/med-1) <= .03 for v in local)
    bpm = 2880000/med
    checks = dict(complete=complete, steady=steady, stable=stable, bars=bars,
                  in_range=hits(LAGS, bpm))
    return dict(bpm=bpm, meter=m, local=[2880000/x for x in local],
                supported=all(checks.values()), **checks)


def ratios(m):
    rates = {'bar': 1/m, '1/2': .5, '2/3': 2/3, '3/4': .75, '4/3': 4/3,
             '3/2': 1.5, '2': 2, '3': 3}
    if m == 4:
        rates['1/3'] = 1/3
    return rates


def pulse(rows):
    out = {k: Counter() for k in ('winner', 'any', 'possible')}
    for r in rows:
        for key, peaks in [('winner', r['peaks'][:1]), ('any', r['peaks']), ('possible', LAGS)]:
            found = [name for name, ratio in ratios(r['meter']).items()
                     if hits(peaks, r['bpm']*ratio)]
            out[key].update(found or ['none'])
    return dict(count=len(rows), **out)


def match(triples, controls):
    pool = list(controls)
    pairs = []
    for r in triples:
        candidates = [(abs(c['bpm']-r['bpm'])/r['bpm'], i) for i, c in enumerate(pool)
                      if c['source'] == r['source']]
        if candidates:
            error, i = min(candidates)
            if error <= .10:
                pairs.append((r, pool.pop(i)))
    return pairs


def inventory(base):
    root = base/'s350-20261213'
    peaks = iter(json.loads(bound(base/'s453-20261220/a.json', PEAKS))[:740])
    for i, (group, _) in enumerate(GROUPS):
        folder = root/(group+'-raw')
        grades = json.loads(bound(folder/'scored.json', GRADES[i]))
        if group == 'old':
            gt = json.loads(bound(base/'neural-reference-20261022/prepared-availability/manifest.private.json',
                                  '47dcabf6c3d683ac2fdb0e5b58f9c60f84644ad4cf24b0558ee872f4aee6510c'))
            ba = json.loads(bound(base/'ballroom-development-20261022/prepared/labels.json',
                                  '50e0713696685ec27e29bc149c061741c6d97901e67651c12778506c84d9b00d'))
            require(all(r['split'] == 'development' for r in ba), 'split')
            truth = {r['track']: r for r in gt['tracks']+ba}
        else:
            truth = json.loads(bound(folder/'truth.json', TRUTH[i]))
        for row, grade in zip(read(root/(group+'.json')), grades, strict=True):
            item = next(peaks)
            require(row['pcm'] == item['pcm'] and item['group'] == group and
                    row['name'] == grade['name'], 'input')
            t = truth[row['key']]
            if row['name'] == 'GTZAN':
                require(t['sha256'] == row['sha'] and t['sample_rate'] == 48000
                        and row['frames'] == t['requested_frames'], 'GTZAN geometry')
            r = clock(t, row['frames'])
            require((r['meter'], r['bpm'], r['complete'], r['steady']) ==
                    (grade['tm'], grade['tempo'], grade['complete'], grade['steady']), 'S350 parity')
            yield dict(r, peaks=item['peaks'], source=row['name'])
    require(next(peaks, None) is None, 'order')


def summary(rows):
    counts = {k: sum(r[k] for r in rows) for k in
              ('complete', 'steady', 'stable', 'bars', 'in_range', 'supported')}
    return dict(count=len(rows), **counts,
                local_hit=sum(any(hits(r['peaks'], x) for x in r['local']) for r in rows),
                pulse=pulse([r for r in rows if r['supported']]))


def report(base):
    rows = list(inventory(base))
    require(len(rows) == 740, 'coverage')
    out = dict(unknown=25)
    supported = {}
    for m, n, expected in [(3, 50, 35), (4, 665, 180)]:
        group = [r for r in rows if r['meter'] == m]
        missed = [r for r in group if not hits(r['peaks'], r['bpm'])]
        require((len(group), len(missed)) == (n, expected), 'S453 parity')
        out[str(m)] = dict(summary(missed), sources={
            s: summary([r for r in missed if r['source'] == s]) for s in ('GTZAN', 'Ballroom')})
        supported[m] = [r for r in missed if r['supported']]
    pairs = match(supported[3], supported[4])
    out['matched'] = dict(triples=pulse([a for a, _ in pairs]), controls=pulse([b for _, b in pairs]),
                          unmatched=len(supported[3])-len(pairs))
    return out


if __name__ == '__main__':
    data = report(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as out:
        json.dump(data, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
