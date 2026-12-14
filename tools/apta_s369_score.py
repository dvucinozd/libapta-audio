# SPDX-License-Identifier: Apache-2.0
"""MIDI-clock diagnostic after freezing S369 whole-mix predictions."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path

import mido
import numpy as np

from apta_rekordbox_grid import _f1
from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s369_transfer import archive, mixtures, DIGEST


def timeline(midi):
    # MIDI ticks are global per file. Track-local delta times restart at zero.
    tempo, meter, attacks = set(), set(), []
    ppq = midi.ticks_per_beat
    require(ppq > 0 and midi.type in (0, 1), 'unsupported MIDI clock')
    for track in midi.tracks:
        tick = 0
        for e in track:
            tick += e.time
            if e.type == 'set_tempo':
                tempo.add((tick, e.tempo))
            if e.type == 'time_signature':
                meter.add((tick, (e.numerator, e.denominator)))
            if e.type == 'note_on' and e.velocity:
                attacks.append(tick/ppq)
    return ([(t/ppq, v) for t, v in sorted(tempo)],
            [(t/ppq, v) for t, v in sorted(meter)], attacks)


def clock(tempo, positions):
    ticks = np.asarray([t for t, _ in tempo])
    periods = np.asarray([u/1e6 for _, u in tempo])
    origins = np.r_[0., np.cumsum(np.diff(ticks)*periods[:-1])]
    idx = np.searchsorted(ticks, positions, side='right')-1
    return origins[idx] + (np.asarray(positions)-ticks[idx])*periods[idx]


def sync(onset, notes):
    # Positive lag means audio follows the aligned note attacks.
    x = np.asarray(onset, dtype=float)
    y = np.zeros_like(x)
    idx = np.rint(np.asarray(notes)*100).astype(int)
    y[idx[(idx >= 0) & (idx < len(x))]] = 1
    x -= x.mean()
    y -= y.mean()
    norm = np.linalg.norm(x)*np.linalg.norm(y)
    if not norm:
        return None, 0.
    cor = np.correlate(np.pad(x, 100), y, 'valid')/norm
    return int(cor.argmax()-100)*10, float(cor.max())


def assess(row, midis):
    d = delivery(row['raw'])
    duration = row['n']/48000
    result = dict(meter=d.meter, grid=bool(d.beats), hide=row['hide'])
    timelines = [timeline(m) for m in midis]
    tempos = {tuple(t) for t, _, _ in timelines if t}
    signatures = {entry for _, m, _ in timelines for entry in m}
    if len(tempos) != 1 or next(iter(tempos))[0][0] != 0:
        return dict(result, status='missing or conflicting tempo')
    if not signatures or min(t for t, _ in signatures) != 0:
        return dict(result, status='missing meter')
    if any(v != (4, 4) for _, v in signatures):
        return dict(result, status='other meter')
    tempo = next(iter(tempos))
    if len({t for t, _ in tempo}) != len(tempo):
        return dict(result, status='missing or conflicting tempo')
    notes = clock(tempo, [t for _, _, attacks in timelines for t in attacks])
    lag, peak = sync(row['onset'], notes)
    result.update(lag=lag, peak=peak)
    if lag is None or abs(lag) > 70 or peak < .10:
        return dict(result, status='sync uncertain')
    steps = int(duration*1e6/min(v for _, v in tempo))+2
    require(steps < 10000, 'bad tempo map')
    seconds = clock(tempo, np.arange(steps))
    truth = [round(t*1000) for t in seconds if t < duration]
    beats = [t for t, _, _ in d.beats]
    bars = [t for t, p, _ in d.beats if p == 0]
    quarters = []
    for q in range(4):
        lo, hi = duration*250*q, duration*250*(q+1)
        quarters.append(_f1([t for t in beats if lo <= t < hi],
                            [t for t in truth if lo <= t < hi]))
    good = _f1(beats, truth) >= .8 and min(quarters) >= .7
    f = _f1(bars, truth[::4])
    result.update(status='supported', beat_ok=good, bar_f1=f,
                  joint=good and d.meter == 4 and f >= .8)
    if result['joint']:
        result['injected'] = row['injected']
    return result


def evaluate(name, digest):
    data = Path(name+'.json').read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    rows = json.loads(data)
    scores = []
    with archive(name) as z:
        for path, row in zip(mixtures(z, name), rows, strict=True):
            if 'raw' not in row:
                scores.append(dict(status='outside duration'))
                continue
            folder = str(Path(path).parent)+'/'
            files = ([folder+'all_src.mid'] if name == 'baby' else
                     [p for p in z.namelist() if p.startswith(folder) and p.endswith('.mid')])
            midis = [mido.MidiFile(file=io.BytesIO(z.read(p))) for p in files]
            scores.append(assess(row, midis))
    print(name, Counter(r['status'] for r in scores))
    print('meter, supported beat, joint, hidden', Counter(
        (r['meter'], r.get('beat_ok'), r.get('joint'), r['hide'])
        for r in scores if 'meter' in r))
    injected = [v for r in scores for v in r.get('injected', [])]
    print('injected hidden', sum(injected), 'of', len(injected))
    return scores


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', choices=DIGEST)
    parser.add_argument('digest')
    args = parser.parse_args()
    scores = evaluate(args.name, args.digest)
    with Path(args.name+'-scores.json').open('x') as out:
        json.dump(scores, out, indent=2)
