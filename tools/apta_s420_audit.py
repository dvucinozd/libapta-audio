# SPDX-License-Identifier: Apache-2.0
"""Read-only S341 delivery inventory. Never promote shadow rates."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import read_reference, score
from apta_s341 import local, read, require, songs, verify
from apta_s341_audit import check_pair, delivery
from apta_s386_capture import bound, packages
from apta_s386_score import grade, reference
from apta_s398_capture import rank as rerank
from apta_s402_capture import decision
from apta_s404_quiet import original
from apta_s408_capture import packages as transfer
from apta_s409_capture import previous
from apta_s412_models import archived
from apta_s416_capture import inputs as paired
from apta_s417_capture import inputs as discovery


def dat(base, rows):
    old = read(base/'s356-20261213/scored.json')
    for p, (_, item, row), s in zip(rows, songs(base), old, strict=True):
        require(p['pcm'] == row['pcm'] and p['raw'] == row['raw'], 'DAT identity')
        path = local(item['dat'])
        data = bound(path, row['dat'])
        check_pair(data, bound(path.with_suffix('.EXT'), row['ext']))
        ref = read_reference(data, row['n'], 48000)
        d = delivery(row['raw'])
        result = score(d, ref)
        require(ref.supported and all(result[a] == s['raw'][b] for a, b in
                [('tempo_ok', 'correct'), ('grid_ok', 'passed'), ('meter_ok', 'met'),
                 ('joint', 'joint')]), 'DAT scores')
        yield p, [(0, 6000000/ref.bpm_x100, 4)], 'DAT', None


def charts(rows, sources, retries):
    for p, (source, o, z, names), retry in zip(rows, sources, retries, strict=True):
        require(p['pcm'] == o['pcm'] and p['raw'] == source['raw'], 'chart identity')
        status, pts = reference(z.read(names[1]), names[0], o['n']/48)
        if retry is not None:
            require(retry['pcm'] == o['pcm'] and retry.get('n', o['n']) == o['n'], 'retry order')
            retry = retry.get('result', retry)
        yield p, pts, status, retry


def packaged(rows, files):
    for r, (digest, z, names) in zip(rows, files, strict=True):
        require(r['source'] == digest, 'package')
        yield r, r, z, names


def inventory(base):
    a, b, c, d, e = original(base)
    f = previous(base)
    require(list(map(len, (a, b, c, d, e, f))) == [44, 119, 78, 32, 26, 103], 'coverage')
    folder = base/'s386-20261214'
    before = json.loads(bound(folder/'capture.json',
                        '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    first = []
    for p, (r, o, z, names) in zip(a, packaged(before, packages(folder)), strict=True):
        require(r.get('raw', p['raw']) == p['raw'] and
                bool(delivery(p['raw']).bpm_x100) == (r['reason'] == 'bypass'), 'S386')
        status, pts = reference(z.read(names[1]), names[0], o['n']/48)
        require(p['pcm'] == o['pcm'], 'S386 PCM')
        first.append((p, pts, status, None))
    yield 'S386', first
    yield 'S356', dat(base, b)
    r = json.loads(bound(base/'s417-20261215/replay.json',
                   '0c17e8f10fb7fa49c7b050be4d5c24ad67efb00ec2926837de13b6f6407a5d6a'))
    yield 'S402', charts(c, discovery(base), r)
    r = json.loads(bound(base/'s416-20261215/replay.json',
                   '3d3c7f3307b1d2199b3ccabc821c626f6fde20cd092b11fa9ecc5f94551402d8'))
    both = list(charts(d+e, paired(base), r))
    yield 'S387', both[:32]
    yield 'S390', both[32:]
    yield 'S408', charts(f, packaged(f, transfer(base)), archived(base)[94:])


def classify(raw, pts, retry):
    d = delivery(raw)
    kind = ('grid' if d.beats else 'tempo') if d.bpm_x100 else 'absent'
    require(d.bpm_x100 or not (d.beats or d.meter), 'invalid output')
    label = grade(d.bpm_x100, pts) if d.bpm_x100 else ('known' if pts else 'unknown')
    row = dict(kind=kind, label=label, meter=bool(d.meter))
    if d.bpm_x100 and pts and label != 'correct':
        row['ratio'] = next((name for name, a, b in [
            ('1/2', 1, 2), ('2/1', 2, 1), ('2/3', 2, 3), ('3/2', 3, 2),
            ('3/4', 3, 4), ('4/3', 4, 3)
        ] if grade(d.bpm_x100*b/a, pts) == 'correct'), 'other')
    if retry is not None:
        if d.bpm_x100:
            require(retry['path'] == 'prior' and retry['raw'] == raw, 'bypass changed')
        else:
            out = delivery(retry['raw'])
            require(retry['path'] != 'prior' and not out.beats and not out.meter, 'retry scope')
            row.update(retry=grade(out.bpm_x100, pts), slow=0 < out.bpm_x100 <= 10000)
    return row


def audit(base):
    verify(base)
    seen, report = set(), {}
    for group, items in inventory(base):
        for p, pts, status, retry in items:
            require(p['pcm'] not in seen, 'duplicate PCM')
            seen.add(p['pcm'])
            r = classify(p['raw'], pts, retry)
            if 'test' in p:
                require(rerank(p['windows']) == p['rates'], 'rank replay')
                state, rate = decision(p)
                require((state, rate) == (p['test']['state'], p['test']['rate'])
                        and (state == 'prior') == (r['kind'] != 'absent'), 'S403 decision')
            for name in (group, 'all'):
                c = report.setdefault(name, Counter())
                c['inputs'] += 1
                c[status] += 1
                c[r['kind']+'_'+r['label']] += 1
                c['meter'] += int(r['meter'])
                if 'ratio' in r:
                    c['ratio_'+r['kind']+'_'+r['ratio']] += 1
                if 'retry' in r:
                    c['retry_'+r['retry']] += 1
                    if r['slow']:
                        c['slow_'+r['retry']] += 1
                if 'test' in p and state != 'prior':
                    key = 'proposal' if state == 'proposal' else 'shadow'
                    c[key+'_'+grade(rate, pts)] += 1
                    if pts:
                        rank = next((i for i, v in enumerate(p['rates'], 1)
                                     if grade(v, pts) == 'correct'), 0)
                        c['rank_'+str(rank)] += 1
    require(len(seen) == 402, 'population')
    return report


if __name__ == '__main__':
    result = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2)
