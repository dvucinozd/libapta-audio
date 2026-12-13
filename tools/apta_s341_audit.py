# SPDX-License-Identifier: Apache-2.0
"""Read-only S363 reference and pulse diagnostics. Keep per-song JSON private."""
import argparse
import json
from pathlib import Path
import struct
import tempfile

import numpy as np

from apta_rekordbox_grid import Delivery, read_reference, score, _f1
from apta_s341 import decode, local, read, require, sha, songs, verify
from rekordbox_tempo_corpus import parse_anlz_bytes


def tag(data, name):
    pos, end = struct.unpack_from('>II', data, 4)
    require(data[:4] == b'PMAI' and 12 <= pos <= end <= len(data), 'header')
    found = []
    while pos < end:
        kind, h, n = struct.unpack_from('>4sII', data, pos)
        require(12 <= h <= n <= end - pos, 'chunk')
        if kind == name:
            found.append((data[pos:pos+h], data[pos+h:pos+n]))
        pos += n
    require(len(found) == 1, 'missing or duplicated tag')
    return found[0]


def check_pair(dat, ext):
    h, body = tag(dat, b'PQTZ')
    e, extra = tag(ext, b'PQT2')
    n = int.from_bytes(h[20:24], 'big')
    require(n >= 16 and len(body) == 8*n and len(e) == 56 and
            len(extra) == 2*n and e[40:44] == h[20:24] and
            e[24:40] == body[:8] + body[-8:], 'DAT/EXT mismatch')
    triples = list(struct.iter_unpack('>HHI', body))
    bpm = triples[0][1]
    require(bpm and all(t == bpm and p == (triples[0][0]-1+i) % 4 + 1
                        for i, (p, t, _) in enumerate(triples)), 'numbering or tempo')
    return max(abs(ms - triples[0][2] - i*6000000/bpm)
               for i, (_, _, ms) in enumerate(triples))


def delivery(raw):
    if 'abstained' in raw:
        return Delivery(0, 0, ())
    beats = tuple(tuple(map(int, x[5:].split())) for x in raw.splitlines()
                  if x.startswith('beat='))
    _, rate, bpm, meter, count = map(int, raw.split('result=')[1].split())
    require(rate == 48000 and len(beats) == count, 'delivery')
    return Delivery(bpm, meter, beats)


def flux(pcm):
    # 40 ms Hann, 10 ms hop. Chunk before the FFT to bound memory.
    x = np.frombuffer(pcm, '<i2').reshape(-1, 2).mean(axis=1)
    windows = np.lib.stride_tricks.sliding_window_view(x, 1920)[::480]
    win = np.hanning(1920)
    last = np.zeros((1, 961))
    parts = []
    for i in range(0, len(windows), 512):
        mag = np.log1p(abs(np.fft.rfft(windows[i:i+512] * win)))
        rise = np.maximum(0, np.diff(mag, axis=0, prepend=last))
        parts.append(np.stack([rise[:, 1:].mean(1), rise[:, 1:6].mean(1)], axis=1))
        last = mag[-1:]
    return np.concatenate(parts)


def pulses(env, times):
    # Local maximum within 40 ms of the timestamp, using window centres.
    idx = np.rint((np.asarray(times)-20)/10).astype(int)
    return env[(idx[:, None] + np.arange(-4, 5)).clip(0, len(env)-1)].max(1)


def diagnose(d, ref, env):
    times = np.array([b[0] for b in d.beats])
    truth = np.asarray(ref.beats)
    period = 6000000/ref.bpm_x100
    # Unwrapped relative to a single reference lattice, never reset per beat.
    delta = times - truth[0] - np.arange(len(times))*period
    delta -= np.round(np.median(delta)/period)*period
    a, b = pulses(env, times), pulses(env, truth)
    ratios = []
    for q in range(4):
        lo, hi = q*ref.duration_ms/4, (q+1)*ref.duration_ms/4
        pred = a[(times >= lo) & (times < hi)].mean(0)
        actual = b[(truth >= lo) & (truth < hi)].mean(0)
        ratios.append((pred / np.maximum(actual, 1e-12)).round(3).tolist())
    out = dict(period=round(period, 2), offsets=[round(float(np.median(v)), 1)
               for v in np.array_split(delta, 4)], drift=int(delta[-1]-delta[0]),
               pulse_ratio=ratios)
    if d.meter:
        phases = np.array([b[1] for b in d.beats])
        f = [_f1(times[phases == j].tolist(), ref.bars) for j in range(4)]
        accents = np.array([a[phases == j].mean(0) for j in range(4)])
        out.update(rotation=int(np.argmax(f)), rotated_f1=max(f),
                   loudest=accents.argmax(0).tolist())
    return out


def audit(base, tmp):
    prior = read(base / 's356-20261213/scored.json')
    results = []
    for (i, item, row), old in zip(songs(base), prior, strict=True):
        p = local(item['dat'])
        dat, ext = p.read_bytes(), p.with_suffix('.EXT').read_bytes()
        require(sha(dat) == row['dat'] and sha(ext) == row['ext'], 'reference changed')
        name = parse_anlz_bytes(dat).track_path.split('/')[-1]
        require(name.casefold() == local(item['path']).name.casefold(), 'path')
        error = check_pair(dat, ext)
        ref = read_reference(dat, row['n'], 48000)
        require(ref.supported and row['corr'] >= .30 and row['corr'] > row['other']
                and row['diff'] <= .25, 'unsupported pair')
        d = delivery(row['raw'])
        result = score(d, ref)
        for key, original in [('tempo_ok', 'correct'), ('grid_ok', 'passed'),
                              ('meter_ok', 'met'), ('joint', 'joint')]:
            require(result[key] == old['raw'][original], 'score changed')
        result.update(index=i, spacing_ms=error, grid=bool(d.beats), meter=d.meter,
                      bpm=d.bpm_x100, corr=row['corr'])
        if d.beats:
            env = flux(decode(item, row, tmp / 'input.wav'))
            result.update(diagnose(d, ref, env))
        results.append(result)
        if len(results) % 10 == 0:
            print(len(results), flush=True)
    require(len(results) == 119, 'missing records')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('private_json', type=Path)
    args = parser.parse_args()
    verify(args.base)
    with tempfile.TemporaryDirectory() as work:
        rows = audit(args.base, Path(work))
    with args.private_json.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print('matched', len(rows))
