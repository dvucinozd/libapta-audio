# SPDX-License-Identifier: Apache-2.0
"""Audit frozen S451 diagnostic traces against existing development grades."""
from collections import Counter, defaultdict
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import mido

from apta_rekordbox_grid import score
from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s405_trace import branch
from apta_s431_capture import GROUPS
from apta_s450_drum_score import reference, report
from apta_s450_drums import MIDI, inventory
from apta_s450_score import regress
from apta_s451_capture import DRUMS

RATIOS = [(1, 'match'), (.5, 'half'), (2, 'double'), (1/3, 'third'), (3, 'triple'),
          (2/3, '2/3'), (1.5, '3/2'), (.75, '3/4'), (4/3, '4/3')]


def level(bpm, target):
    if not bpm:
        return 'missing'
    return next((name for ratio, name in RATIOS if abs(bpm/target/ratio-1) <= .01), 'other')


def stage(d, target, complete, passed, meter, joint):
    rate = level(d.bpm_x100/100, target)
    if rate == 'missing':
        return 'no_bpm'
    if rate != 'match':
        return 'wrong_rate'
    if not d.beats:
        return 'bpm_only'
    if not complete:
        return 'ungraded_grid'
    if not passed:
        return 'failed_grid'
    if not d.meter:
        return 'no_meter'
    if d.meter != meter:
        return 'wrong_meter'
    return 'joint' if joint else 'wrong_bar'


def lag_diagnostic(pairs, target):
    # S341 hop: 128 samples at 12 kHz. Ties follow the first lag.
    if not pairs:
        return 'unavailable', 'unavailable', 'none'
    winner, _ = max(pairs, key=lambda x: x[1])
    centre = 5625 / winner
    near = [v for k, v in pairs if level(5625/k, target) == 'match']
    rank = 'no_bin'
    if near:
        best = max(near)
        rank = 'weak' if best < .14 else str(1+sum(v > best for _, v in pairs))
    window = 'inside' if abs(target/centre-1) <= .025 else 'outside'
    return level(centre, target), window, rank


def diagnostic(trace, row, target, complete, passed, meter, joint):
    lines = trace['lines']
    route = branch(lines, row['raw'])
    require(row['pcm'] == trace['pcm'] and route == trace['route'], 'trace identity')
    d = delivery(row['raw'])
    pairs = [(int(k), float(v)) for s in lines if s.startswith('strength ')
             for _, k, v in [s.split()]]
    require([k for k, _ in pairs] == list(range(19, 141)) or
            (not pairs and route in ('stop short', 'stop silence')), 'lag trace')
    winner, window, rank = lag_diagnostic(pairs, target)
    if pairs:
        mark, = [s for s in lines if s.startswith('lag ')]
        k = int(mark.split()[1])
        require(k == max(pairs, key=lambda p: p[1])[0] or
                (k == 0 and max(v for _, v in pairs) <= 0), 'lag winner')
    first = next((i for i, s in enumerate(lines) if s.startswith('frequency false ')), None)
    rejected = []
    refined, phase = 'missing', 'not_tested'
    if first is not None:
        refined = level(int(lines[first].split()[2])/1000, target)
        segment = lines[first+1:]
        end = next(i for i, s in enumerate(segment) if s.startswith('choices '))
        valid = segment[end].split()[1:].count('true')
        for s in segment[:end]:
            if s.startswith('support '):
                at, best = map(float, s.split()[1:])
                if at < 1.2:
                    rejected.append('floor')
                elif at < .60*best:
                    rejected.append('relative')
        phase = ('none' if not valid else 'accepted' if route == 'grid' else 'ambiguous')
    return dict(stage=stage(d, target, complete, passed, meter, joint),
                route=route, rate=level(d.bpm_x100/100, target), lag=winner,
                window=window, rank=rank, refined=refined, phase=phase, rejected=rejected,
                output='grid' if d.beats else 'bpm' if d.bpm_x100 else 'missing')


def summary(rows):
    out = {k: Counter(r[k] for r in rows) for k in
           ('stage', 'route', 'rate', 'output', 'lag', 'window', 'rank', 'refined', 'phase')}
    out['refined_phase'] = Counter(r['phase'] for r in rows if r['refined'] == 'match')
    out['correct_rate_no_grid'] = Counter(r['route'] for r in rows if r['stage'] == 'bpm_only')
    out['outside_rank'] = Counter(r['rank'] for r in rows if r['window'] == 'outside')
    out['refined_phase_rejections'] = Counter(reason for r in rows if r['refined'] == 'match'
                                              and r['phase'] == 'none' for reason in r['rejected'])
    out['count'] = len(rows)
    return out


def evaluate(base, labels, traces):
    verify(base)
    controls = regress(base, labels)
    require((controls['aligned_bars'], controls['joint']) == (29, 11), 'S446 grades')
    groups = defaultdict(list)
    excluded = Counter()
    sources = defaultdict(Counter)
    stream = iter(traces)
    for group, _ in GROUPS:
        root = base/'s350-20261213'
        for row, g in zip(read(root/f'{group}.json'), read(root/f'{group}-raw/scored.json'), strict=True):
            trace = next(stream)
            require(trace['group'] == group and row['name'] == g['name'], 'clip identity')
            m = g['tm']
            r = diagnostic(trace, row, g['tempo'], g['complete'], g['good'], m, g['joint'])
            require((r['rate'] == 'match') == g['tempo_ok'] and
                    (r['output'] == 'grid') == g['grid'], 'clip parity')
            if m not in (3, 4):
                excluded['unknown_meter'] += 1
                continue
            groups[f'clips_{m}'].append(r)
            # Exploratory split after scoring. Never feed source or grades to the probe.
            require(g['name'] in ('GTZAN', 'Ballroom'), 'clip collection')
            sources[f"{g['name']}_{m}"].update(
                clips=1, complete=int(g['complete']), steady_complete=int(g['complete'] and g['steady']),
                outside=int(r['window'] == 'outside'), refined_match=int(r['refined'] == 'match'),
                no_bpm=int(r['stage'] == 'no_bpm'), grid=int(g['grid']), joint=int(g['joint']))
            if g['complete'] and g['steady']:
                groups[f'steady_{m}'].append(r)
    folder = base/'s450-20261220'
    drums = json.loads(bound(folder/'drums.json', DRUMS))
    with ZipFile(io.BytesIO(bound(folder/'midi.zip', MIDI))) as z:
        old = json.dumps(report(z, drums), sort_keys=True, indent=2, allow_nan=False)+'\n'
        require(sha(old.encode()) == '69f55ab84e9b95bbb391d2ee978138e46797889344ba89ace487fa23e14dd8d8',
                'S450B parity')
        for row, meta in zip(drums, inventory(z), strict=True):
            trace = next(stream)
            require(trace['group'] == 'drums' and trace['pcm'] == row['pcm'], 'drum identity')
            midi = mido.MidiFile(file=io.BytesIO(z.read('groove/'+meta['midi_filename'])))
            ref, status = reference(midi, meta, row)
            if not ref:
                excluded[status] += 1
                continue
            g = score(delivery(row['raw']), ref)
            m = ref.numerator
            groups[f'drums_{m}'].append(diagnostic(trace, row, ref.bpm_x100/100, True,
                                                  g['grid_ok'], m, g['joint']))
    require(next(stream, None) is None and excluded == {'unknown_meter': 25, 'alignment': 1}
            and [len(groups[k]) for k in ('clips_3', 'clips_4', 'drums_3', 'drums_4')]
            == [50, 665, 4, 11], 'coverage')
    return dict(by_source=sources, excluded=excluded, results={k: summary(v) for k, v in groups.items()})


if __name__ == '__main__':
    rows = json.loads(bound(Path('trace.json'), sys.argv[3]))
    result = evaluate(Path(sys.argv[1]), Path(sys.argv[2]), rows)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
