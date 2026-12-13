# SPDX-License-Identifier: Apache-2.0
"""Native-rate and header-free controls for the four S365 pairs."""
import argparse
import json
from pathlib import Path
import subprocess
import wave

import numpy as np

from apta_rekordbox_grid import read_reference, score
from apta_s341 import sha, require
from apta_s341_audit import delivery, tag, check_pair
from apta_s341_origin import alignment
from apta_s365_pairs import selected, grid_delta
from apta_s364_transfer import skip


def ff(file, *args):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(file),
                                    '-map', '0:a:0', *args], timeout=90)


def pcm(file, rate):
    return ff(file, '-ar', str(rate), '-ac', '2', '-f', 's16le', '-')


def run(base, prepare):
    folder = Path('native')
    if prepare:
        folder.mkdir()
    results = []
    for j, (_, _, row) in enumerate(selected(base), 1):
        name = f'APTA-S365-{j:02}'
        src = Path('import') / (name+'.mp3')
        require(sha(src.read_bytes()) == row['source'], 'source')
        raw = folder / (name+'-frames.mp3')
        wav = folder / (name+'-native.wav')
        trim, rate = skip(src)
        require((trim, rate) == (1105, 44100), 'unexpected trim')
        frames = ff(src, '-c:a', 'copy', '-f', 'data', '-')
        if prepare:
            raw.write_bytes(frames)
            ff(src, '-c:a', 'pcm_s16le', str(wav))
        require(raw.read_bytes() == frames and skip(raw) == (0, rate), 'raw frames')
        with wave.open(str(wav)) as f:
            require(f.getparams()[:3] == (2, 2, rate), 'native format')
            audio = f.readframes(f.getnframes())
        require(audio == pcm(src, rate), 'native PCM')
        direct = pcm(src, 48000)
        require(sha(direct) == row['pcm'], 'direct decode')
        resampled = pcm(wav, 48000)
        require(len(resampled) == len(direct), 'resampled duration')
        diff = np.frombuffer(resampled, '<i2').astype(float) - np.frombuffer(direct, '<i2')
        print('native S16 then resample, peak and RMS in LSB', abs(diff).max(),
              np.mean(diff**2)**.5, flush=True)
        untrimmed = pcm(raw, rate)
        require(untrimmed[trim*4:trim*4+len(audio)] == audio, 'untrimmed PCM')
        if prepare:
            print(name, 'verified', flush=True)
            continue
        x = np.frombuffer(audio, '<i2')
        x = np.mean(x[:len(x)//588*588].reshape(-1, 588).astype(float)**2, axis=1)**.25
        grids = {}
        result = {}
        for file in (wav, raw, src, src.with_suffix('.wav')):
            dat = (Path('refs') / (file.name+'.DAT')).read_bytes()
            ext = (Path('refs') / (file.name+'.EXT')).read_bytes()
            check_pair(dat, ext)
            for blob in (dat, ext):
                require(file.name in tag(blob, b'PPTH')[1].decode('utf-16-be'), 'path')
            ref = read_reference(dat, row['n'], 48000)
            require(ref.supported, 'coverage')
            grids[file] = ref.beats
            y = np.frombuffer(tag(ext, b'PWV3')[1], dtype='u1') & 31
            n = min(len(x), len(y))
            shifts = [alignment(a, b)[0] for a, b in zip(np.array_split(x[:n], 4),
                                                        np.array_split(y[:n], 4))]
            result[file.name] = [ref.bpm_x100, shifts, score(delivery(row['raw']), ref)['grid_ok']]
        result['native_raw'] = grid_delta(grids[wav], grids[raw])
        result['raw_mp3'] = grid_delta(grids[raw], grids[src])
        result['native_48'] = grid_delta(grids[wav], grids[src.with_suffix('.wav')])
        print(result, flush=True)
        results.append(result)
    if not prepare:
        with Path('native.json').open('x') as out:
            json.dump(results, out, indent=2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    run(args.base, args.prepare)
