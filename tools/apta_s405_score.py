# SPDX-License-Identifier: Apache-2.0
"""Join frozen S405 traces with original clocks and independent model events."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import read_reference
from apta_s341 import local, require, songs, verify
from apta_s341_audit import check_pair, delivery
from apta_s370_phase import frozen
from apta_s379_score import rate, verdict
from apta_s386_capture import bound, packages
from apta_s386_score import grade, reference
from apta_s399_consensus import choose
from apta_s390_capture import packages as pairs, transfer
from apta_s402_capture import decision, sources
from apta_s404_quiet import original
from apta_s404_score import score as replay
from apta_s405_trace import branch, votes


def clocks(base, groups):
    for i, group in enumerate(groups):
        if i == 1:
            for p, (_, item, row) in zip(group, songs(base), strict=True):
                require(p['pcm'] == row['pcm'] and p['raw'] == row['raw'], 'DAT order')
                if decision(p)[0] == 'absent':
                    continue
                path = local(item['dat'])
                dat = bound(path, row['dat'])
                check_pair(dat, bound(path.with_suffix('.EXT'), row['ext']))
                ref = read_reference(dat, row['n'], 48000)
                require(ref.supported, 'DAT coverage')
                yield p, 'DAT', ref.bpm_x100
            continue
        folder = ('s386', '', 's402', 's387', 's390')[i]
        reader = (packages, None, sources, pairs, transfer)[i]
        for p, (_, z, names) in zip(group, reader(base/(folder+'-20261214')), strict=True):
            if decision(p)[0] == 'absent':
                continue
            yield p, folder, (z.read(names[1]), names[0])


def checked(row, pcm):
    require(row['pcm'] == pcm and branch(row['lines'], row['raw']) == row['branch'],
            'trace order')
    if 'vote' in row:
        require(votes(row['windows'], row['rates']) == row['vote'], 'vote replay')


def changes(a, b):
    rate0 = a['vote']['winner']
    require(rate0 and len(a['windows']) == len(b['windows']), 'original proposal')
    rank = next((i for i, v in enumerate(b['rates'], 1) if abs(v-rate0)*100 <= rate0), 0)
    blocks = b['vote']['blocks']
    failed = next((i for i, q in enumerate(blocks) if q['reasons']), None)
    start = a['n']//96000-2
    delta = Counter()
    for i, (x, y) in enumerate(zip(a['windows'], b['windows'], strict=True)):
        overlap = 3*i < start+4 and 3*i+12 > start
        before, after = [abs(w[1]-rate0)*100 <= rate0 for w in (x, y)]
        if before != after:
            delta[('lost' if before else 'gained')+('_in' if overlap else '_out')] += 1
    out = dict(rank=rank, first_failed=failed, reasons=b['vote']['failed'],
               delta=dict(delta), changed_rank=a['rates'] != b['rates'],
               old_candidates=choose(b['windows'], a['rates']),
               old_windows=choose(a['windows'], b['rates']))
    if failed is not None:
        block = blocks[failed]
        out['shortfall'] = (2*block['n']+2)//3-block['scores'][0][1]
        out['same_winner'] = bool(rank and b['rates'][rank-1] == block['winner'])
        out['overlap'] = 3*block['start'] < start+4 and 3*(block['start']+block['n']-1)+12 > start
    return out


def evaluate(base, capture, digest):
    verify(base)
    cases = frozen(base/'s379-20261214',
                   'f3577d2589d6c483a17536dd9f4a79866a75824b127175afdf08c41c78f62263', 11)
    cases += frozen(Path.cwd(), digest, 5)
    models = {c['pcm']: c for c in cases}
    require(len(models) == 16, 'model identities')
    quiet = json.loads(bound(base/'s404-20261214/capture.json',
                       '7528e632a61f2412a6adf2d3f9d9b3886de9f2acf75f56b12571011a2be6643c'))
    old = json.loads(bound(base/'s404-20261214/scores.json',
                     'de3c4313d3274a1fae29361194110be5216974c62f7ec18a6f8e5395b75f786c'))
    require(replay(base, quiet) == old, 'S404 replay')
    prior, paired = [], []
    for p, source, ref in clocks(base, original(base)):
        state, candidate = decision(p)
        if state == 'prior':
            row = capture['prior'][len(prior)]
        else:
            idx = len(paired)
            row, after = capture['pairs'][idx]
            checked(after, quiet[idx][1]['pcm'])
        checked(row, p['pcm'])
        require(row['raw'] == p['raw'], 'raw')
        duration = row['n']/48000
        if source == 'DAT':
            target = ref
        else:
            status, pts = reference(*ref, duration*1000)
            require(status in ('stable', 'variable'), 'chart')
            target = 6000000/pts[0][1] if pts else None

        def classify(value):
            if target is None:
                return 'unknown'
            return grade(value, pts) if source != 'DAT' else (
                'correct' if abs(value-target)*100 <= target else 'wrong')

        if state == 'proposal':
            require(classify(candidate) == old[idx]['label'], 'proposal grade')
            paired.append(dict(**old[idx], **changes(row, after), source=source,
                               after_branch=after['branch'], before_branch=row['branch']))
            continue
        d = delivery(p['raw'])
        r = dict(source=source, branch=row['branch'], label=classify(d.bpm_x100),
                 ratio=d.bpm_x100/target if target else None,
                 rank=next((k for k, v in enumerate(p['rates'], 1)
                            if classify(v) == 'correct'), 0))
        if not d.beats and source in ('DAT', 's402'):
            cap = models.pop(p['pcm'])
            rates = [rate(cap[k][0], duration) for k in ('beat_this', 'madmom')]
            r['evidence'] = ('unknown' if not target else
                             verdict(rates, d.bpm_x100/100, target/100).replace('DAT', 'reference'))
        prior.append(r)
    require(len(prior) == len(capture['prior']) == 94 and
            len(paired) == len(capture['pairs']) == 19 and len(models) == 2, 'coverage')
    return dict(prior=prior, pairs=paired)


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = evaluate(Path(sys.argv[1]), data, sys.argv[4])
    print(Counter((r['branch'], r['label']) for r in results['prior']))
    print(Counter((r['label'], r['evidence']) for r in results['prior'] if 'evidence' in r))
    print(Counter((r['label'], r['state'], r['rank'], tuple(r['reasons']))
                  for r in results['pairs']))
    with Path(sys.argv[5]).open('x') as out:
        json.dump(results, out, allow_nan=False)
