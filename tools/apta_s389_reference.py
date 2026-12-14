# SPDX-License-Identifier: Apache-2.0
"""Prepare anonymized S387 PCM and compare independent Rekordbox clocks."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile
import wave

import numpy as np

from apta_rekordbox_grid import read_reference
from apta_s341 import require, sha
from apta_s341_audit import check_pair, tag
from apta_s341_origin import alignment
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s386_score import reference
from apta_s387_capture import packages
from apta_s387_score import evaluate
from apta_s388_capture import baseline


def selection(folder):
    records = baseline(folder)
    scores = json.loads(bound(folder/'scores.json',
                              'afc7bd15df6e4832dfa5ed13aedac63e76a0b61b37aaba981a79e01a40dae4b3'))
    require(evaluate(folder, records) == scores, 'S387 replay')
    chosen = [(p['pcm'], i, s['after']) for i, (p, s) in enumerate(zip(records, scores, strict=True))
              if s['matched'] and s['before'] == 'absent' and p['paired']]
    require(Counter(k for _, _, k in chosen) == Counter(correct=13, half=1, double=1), 'cohort')
    return {i: (f'APTA-S389-{j:02}.wav', records[i], k)
            for j, (_, i, k) in enumerate(sorted(chosen), 1)}


def verify_pcm(path, record):
    with wave.open(str(path)) as f:
        require(f.getparams()[:4] == (2, 2, 48000, record['n']), 'geometry')
        pcm = f.readframes(record['n'])
        require(sha(pcm) == record['pcm'], 'PCM mismatch')
        return pcm


def waveform(pcm, ext):
    samples = np.frombuffer(pcm, '<i2')
    x = np.mean(samples[:len(samples)//640*640].reshape(-1, 640).astype(float)**2, axis=1)**.25
    y = np.frombuffer(tag(ext, b'PWV3')[1], dtype='u1') & 31
    n = min(len(x), len(y))
    require(abs(len(x)-len(y)) <= 38, 'waveform duration')
    return [alignment(a, b) for a, b in zip(np.array_split(x[:n], 4), np.array_split(y[:n], 4))]


def filename(data):
    path = tag(data, b'PPTH')[1].decode('utf-16-be').rstrip('\0')
    return path.replace('\\', '/').split('/')[-1].casefold()


def collect(folder, root, *, select=selection, prefix='APTA-S389-'):
    wanted = {name.casefold(): name for name, _, _ in select(folder).values()}
    pairs = {}
    for path in root.rglob('*.DAT'):
        data = path.read_bytes()
        if prefix.encode('utf-16-be') not in data:
            continue
        key = filename(data)
        if key in wanted:
            require(key not in pairs, 'duplicate reference')
            ext = path.with_suffix('.EXT').read_bytes()
            require(filename(ext) == key, 'mismatched EXT')
            check_pair(data, ext)
            pairs[key] = (data, ext)
    require(pairs.keys() == wanted.keys(), f'found {len(pairs)} of {len(wanted)}')
    Path('refs').mkdir()
    for key, pair in pairs.items():
        for suffix, data in zip(('.DAT', '.EXT'), pair):
            (Path('refs')/(wanted[key]+suffix)).write_bytes(data)


def prepare(folder, tmp, *, select=selection, sources=packages):
    cohort = select(folder)
    Path('import').mkdir()
    src = tmp/'source.mp3'
    for i, (_, z, names) in enumerate(sources(folder)):
        if i not in cohort:
            continue
        name, record, _ = cohort[i]
        src.write_bytes(z.read(names[0]))
        path = Path('import')/name
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-n',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', path])
        verify_pcm(path, record)
    require(len(list(Path('import').glob('*.wav'))) == len(cohort), 'incomplete')


def agreement(bpm, chart, candidate):
    chart_ok = abs(bpm-chart) <= .01*chart
    candidate_ok = abs(bpm-candidate) <= .01*candidate
    return ('both' if candidate_ok else 'chart') if chart_ok else (
        'candidate' if candidate_ok else 'neither')


def score(folder, *, select=selection, sources=packages):
    cohort = select(folder)
    results = []
    for i, (_, z, names) in enumerate(sources(folder)):
        if i not in cohort:
            continue
        name, record, kind = cohort[i]
        pcm = verify_pcm(Path('import')/name, record)
        dat, ext = [(Path('refs')/(name+suffix)).read_bytes() for suffix in ('.DAT', '.EXT')]
        for data in (dat, ext):
            require(filename(data) == name.casefold(), 'pair')
        check_pair(dat, ext)
        shifts = waveform(pcm, ext)
        require(all(abs(lag) <= 1 and peak >= .30 for lag, peak, _ in shifts), 'waveform mismatch')
        ref = read_reference(dat, record['n'], 48000)
        _, points = reference(z.read(names[1]), names[0], record['n']/48)
        require(points, 'chart')
        chart = 6000000/points[0][1]
        vote = agreement(ref.bpm_x100, chart, record['paired']) if ref.supported else 'unknown'
        results.append(dict(kind=kind, vote=vote, chart=chart, proposal=record['paired'],
                            rb=ref.bpm_x100, dat=sha(dat), ext=sha(ext), shifts=shifts))
    require(len(results) == len(cohort), 'coverage')
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--collect', type=Path)
    args = parser.parse_args()
    if args.prepare:
        with tempfile.TemporaryDirectory() as work:
            prepare(args.folder, Path(work))
    elif args.collect:
        collect(args.folder, args.collect)
    else:
        rows = score(args.folder)
        print(Counter((r['kind'], r['vote']) for r in rows))
        with Path('scores.json').open('x') as out:
            json.dump(rows, out, allow_nan=False)
