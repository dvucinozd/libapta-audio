# SPDX-License-Identifier: Apache-2.0
"""Paired S365 clock audit. Private filenames, audio and reports stay outside Git."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np

from apta_rekordbox_grid import read_reference, score
from apta_s341 import decode, local, require, sha, songs, verify
from apta_s341_audit import check_pair, delivery, tag
from apta_s341_origin import alignment
from apta_s364_transfer import skip


def selected(base):
    log = (base / 's363-20261213/origin-all.log').read_bytes()
    require(sha(log) == 'ae78c751d78acd4cb3bd886ba4652d448938e78aa1ed550ab64ef15ce72dcc37',
            'changed selection')
    ids = {int(l.split()[0]) for l in log.splitlines()[:52] if int(l.split()[3]) > 32}
    rows = [(i, item, row) for i, item, row in songs(base) if i in ids]
    require(len(rows) == 4, 'incomplete cohort')
    return rows


def prepare(base, rows, tmp):
    folder = Path('import')
    folder.mkdir()
    manifest = {}
    for j, (i, item, row) in enumerate(rows, 1):
        stem = f'APTA-S365-{j:02}'
        wav = tmp / 'input.wav'
        decode(item, row, wav)
        run = subprocess.run([str(base / 's356-20261213/control'), str(wav)],
                             check=True, capture_output=True, timeout=90, text=True)
        require(run.stdout == row['raw'], 'changed S341')
        for ext, source in [('wav', wav), ('mp3', local(item['path']))]:
            path = folder / (stem + '.' + ext)
            path.write_bytes(source.read_bytes())
            manifest[path.name] = sha(path.read_bytes())
            if ext == 'mp3':
                require(manifest[path.name] == row['source'], 'source changed')
        print(stem, i, 'verified', flush=True)
    with Path('manifest.json').open('x') as out:
        json.dump(manifest, out, indent=2)


def grid_delta(a, b):
    # Positive if the grid in b occurs later. Align by nearest beat, not row index.
    a, b = np.asarray(a), np.asarray(b)
    require(min(len(a), len(b)) >= 16, 'missing grid')
    idx = np.searchsorted(b, a).clip(1, len(b)-1)
    idx -= (a-b[idx-1] <= b[idx]-a)
    err = b[idx]-a
    return [float(np.median(q)) for q in np.array_split(err, 4)]


def check_copy(mp3, copy, row):
    def ff(path, *args):
        return subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
                                        '-map', '0:a:0', *args], timeout=90)

    def packets(path):
        return sha(ff(path, '-c:a', 'copy', '-f', 'data', '-'))

    require(packets(mp3) == packets(copy), 'changed audio packets')
    require(skip(mp3) == skip(copy), 'changed packet trim')
    require(sha(ff(copy, '-ar', '48000', '-ac', '2', '-f', 's16le', '-')) == row['pcm'],
            'changed PCM after remux')


def compare(j, item, row, manifest, remux=False):
    stem = f'APTA-S365-{j:02}'
    wav, mp3 = [Path('import') / (stem+'.'+ext) for ext in ('wav', 'mp3')]
    for path in (wav, mp3):
        require(sha(path.read_bytes()) == manifest[path.name], 'changed import')
    require(manifest[mp3.name] == row['source'], 'source identity')
    with wave.open(str(wav)) as f:
        require(f.getparams()[:4] == (2, 2, 48000, row['n']), 'geometry')
        pcm = f.readframes(row['n'])
    require(sha(pcm) == row['pcm'], 'PCM identity')
    samples = np.frombuffer(pcm, '<i2')
    x = np.mean(samples[:len(samples)//640*640].reshape(-1, 640).astype(float)**2, axis=1)**.25
    d = delivery(row['raw'])
    trim, rate = skip(mp3)
    result = dict(trim=trim, rate=rate)
    grids = {}
    sources = [('wav', wav), ('mp3', mp3), ('old', local(item['path']))]
    if remux:
        copy = Path('remux') / (stem+'-copy.mp3')
        check_copy(mp3, copy, row)
        sources.append(('copy', copy))
    for kind, audio in sources:
        if kind == 'old':
            path = local(item['dat'])
        else:
            path = Path('refs') / (audio.name+'.DAT')
        dat, ext = path.read_bytes(), path.with_suffix('.EXT').read_bytes()
        if kind == 'old':
            require(sha(dat) == row['dat'] and sha(ext) == row['ext'], 'old reference')
        for blob in (dat, ext):
            name = tag(blob, b'PPTH')[1].decode('utf-16-be').rstrip('\0').split('/')[-1]
            require(name.casefold() == audio.name.casefold(), 'reference name')
        check_pair(dat, ext)
        ref = read_reference(dat, row['n'], 48000)
        require(ref.supported, 'unsupported')
        grids[kind] = ref
        s = score(d, ref)
        y = np.frombuffer(tag(ext, b'PWV3')[1], dtype='u1') & 31
        n = min(len(x), len(y))
        shifts = [alignment(a, b) for a, b in zip(np.array_split(x[:n], 4),
                                                  np.array_split(y[:n], 4))]
        result[kind] = dict(dat=sha(dat), ext=sha(ext), bpm=ref.bpm_x100,
                            count=len(ref.beats), waveform=shifts, f1=s['beat_f1'],
                            quarters=s['quarter_f1'], passed=s['grid_ok'], joint=s['joint'])
    for src, dst in [('wav', 'mp3'), ('mp3', 'old'), ('wav', 'old')]:
        result[src+'_'+dst] = grid_delta(grids[src].beats, grids[dst].beats)
    result['wav_s341'] = grid_delta(grids['wav'].beats, [b[0] for b in d.beats])
    if remux:
        result['copy_mp3'] = grid_delta(grids['copy'].beats, grids['mp3'].beats)
        result['wav_copy'] = grid_delta(grids['wav'].beats, grids['copy'].beats)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--remux', action='store_true')
    args = parser.parse_args()
    verify(args.base)
    rows = selected(args.base)
    if args.prepare:
        with tempfile.TemporaryDirectory() as work:
            prepare(args.base, rows, Path(work))
    else:
        manifest = json.loads(Path('manifest.json').read_text())
        results = [compare(j, item, row, manifest, args.remux)
                   for j, (_, item, row) in enumerate(rows, 1)]
        with Path('remux.json' if args.remux else 'results.json').open('x') as out:
            json.dump(results, out, indent=2)
