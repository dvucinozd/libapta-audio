# SPDX-License-Identifier: Apache-2.0
"""Paired playback-speed audit on the frozen S391 cohort."""
import argparse
from collections import Counter
import json
from pathlib import Path
import wave

from apta_rekordbox_grid import read_reference
from apta_s341 import require, sha
from apta_s341_audit import check_pair
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s389_reference import agreement, collect, filename, verify_pcm, waveform
from apta_s391_reference import selection

TARGETS = (176, 179, 180, 181, 186)


def scale(chart, target):
    hz = round(48000 * target * 100 / chart)
    return hz, chart * hz / 48000


def render(src, dst, hz, n):
    run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-n',
         '-i', src, '-map', '0:a:0', '-af', f'asetrate={hz},aresample=48000',
         '-c:a', 'pcm_s16le', '-map_metadata', '-1', dst])
    with wave.open(str(dst)) as f:
        frames = f.getnframes()
        require(f.getparams()[:3] == (2, 2, 48000) and
                abs(frames-n*48000/hz) <= 2, 'speed or geometry')
        pcm = f.readframes(frames)
        require(len(pcm) == frames*4, 'short read')
        return dict(n=frames, pcm=sha(pcm))


def prepare(folder, prior):
    group = selection(folder)
    scores = json.loads(bound(prior/'scores.json',
                        '6488994c676f190fca2afa9d71e1416a5efa82c95f947be4924196c12c27ffae'))
    Path('import').mkdir()
    rows = []
    for i, s in zip(sorted(group), scores, strict=True):
        name, record, kind = group[i]
        require(s['kind'] == kind and s['proposal'] == record['paired'], 'binding')
        src = prior/'import'/name
        verify_pcm(src, record)
        for target in TARGETS:
            hz, rate = scale(s['chart'], target)
            dst = Path('import')/f'APTA-S392-{len(rows)+1:02}.wav'
            rows.append(dict(name=dst.name, source=record['pcm'], target=target,
                             rate=rate, hz=hz, **render(src, dst, hz, record['n'])))
    validate(rows)
    with Path('manifest.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(Path('manifest.json').read_bytes()))


def validate(rows):
    require(len(rows) == len({r['pcm'] for r in rows}) == len({r['name'] for r in rows})
            == 4*len(TARGETS), 'duplicate or missing variants')
    require(len({r['source'] for r in rows}) == 4 and
            len({(r['source'], r['target']) for r in rows}) == len(rows) and
            all(r['target'] in TARGETS for r in rows), 'incomplete pairs')


def score(rows):
    results = []
    for r in rows:
        name = r['name']
        pcm = verify_pcm(Path('import')/name, r)
        dat, ext = [(Path('refs')/(name+suffix)).read_bytes() for suffix in ('.DAT', '.EXT')]
        require(filename(dat) == filename(ext) == name.casefold(), 'pair')
        check_pair(dat, ext)
        shifts = waveform(pcm, ext)
        require(all(abs(lag) <= 1 and peak >= .30 for lag, peak, _ in shifts), 'waveform')
        ref = read_reference(dat, r['n'], 48000)
        vote = agreement(ref.bpm_x100, r['rate'], r['rate']/2) if ref.supported else 'unknown'
        results.append(dict(target=r['target'], vote=vote, rb=ref.bpm_x100,
                            shifts=shifts, dat=sha(dat), ext=sha(ext)))
    return results


def common(rows):
    return all(r['vote'] == ('chart' if r['target'] < 180 else 'candidate')
               for r in rows if r['target'] != 180)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', type=Path, nargs=2)
    mode.add_argument('--manifest')
    parser.add_argument('--collect', type=Path)
    args = parser.parse_args()
    if args.prepare:
        prepare(*args.prepare)
    else:
        rows = json.loads(bound(Path('manifest.json'), args.manifest))
        validate(rows)
        if args.collect:
            cohort = {i: (r['name'], r, None) for i, r in enumerate(rows)}
            collect(Path.cwd(), args.collect, select=lambda _: cohort, prefix='APTA-S392-')
        else:
            result = score(rows)
            print(Counter((r['target'], r['vote']) for r in result), 'common', common(result))
            with Path('scores.json').open('x') as out:
                json.dump(result, out, allow_nan=False)
