# SPDX-License-Identifier: Apache-2.0
"""Synthetic clock controls. Run in a new private directory under WSL."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np

from apta_s341 import sha, require, verify
from apta_s341_audit import delivery, tag
from apta_s341_origin import alignment
from apta_rekordbox_grid import read_reference


def beats(rate):
    return rate//5 + np.arange(192)* (rate//2)


def generate():
    folder = Path('import')
    folder.mkdir()
    manifest = {}
    for rate in (44100, 48000):
        rng = np.random.default_rng(364)
        signal = np.zeros(96*rate)
        t = np.arange(rate//4)/rate
        for i, start in enumerate(beats(rate)):
            kick = np.cos(2*np.pi*(56*t+6*(1-np.exp(-50*t))))*np.exp(-22*t)
            attack = rng.uniform(-1, 1, len(t))*np.exp(-160*t)
            gain = (1 if i%4 == 0 else .60)*rng.uniform(.85, 1)
            signal[start:start+len(t)] = gain*(.60*kick+.23*attack)
        wav = folder / f'APTA-S364-{rate}-PCM.wav'
        with wave.open(str(wav), 'wb') as f:
            f.setparams((2, 2, rate, 0, 'NONE', ''))
            f.writeframes(np.repeat(np.rint(signal*32767).astype('<i2'), 2).tobytes())
        for name, opts in [('CBR', ['-b:a', '320k']), ('VBR', ['-q:a', '2']),
                           ('noXing', ['-b:a', '320k', '-write_xing', '0'])]:
            dst = folder / f'APTA-S364-{rate}-{name}.mp3'
            subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(wav),
                            '-c:a', 'libmp3lame', *opts, str(dst)], check=True, timeout=90)
        manifest[rate] = beats(rate).tolist()
    Path('beats.json').write_text(json.dumps(manifest))
    Path('files.json').write_text(json.dumps({p.name: sha(p.read_bytes())
                                             for p in sorted(folder.iterdir())}, indent=2))


def lag(a, b):
    # Positive if the same samples arrive later in b. Search ±100 ms at 48 kHz.
    n = 262144
    u, v = np.fft.rfft(a, n), np.fft.rfft(b, n)
    c = np.fft.irfft(u.conj()*v, n)
    return int(np.argmax(np.r_[c[-4800:], c[:4801]]))-4800


def phase(times, offset=0):
    if not len(times):
        return None
    return float(np.median((np.asarray(times)-200-offset+250)%500-250))


def measure(base, tmp, refs):
    verify(base)
    binary = base / 's356-20261213/control'
    files = json.loads(Path('files.json').read_text())
    require(len(files) == 8, 'incomplete controls')
    rows = {}
    for name in sorted(files, key=lambda x: (not x.endswith('.wav'), x)):
        src = Path('import') / name
        require(sha(src.read_bytes()) == files[name], 'changed fixture')
        wav = tmp / 'input.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', str(src),
                        '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(wav)],
                       check=True, timeout=90)
        with wave.open(str(wav)) as f:
            pcm = np.frombuffer(f.readframes(f.getnframes()), '<i2')[::2].astype(float)
        rate = name.split('-')[2]
        if name.endswith('.wav'):
            np.save(tmp / rate, pcm)
        orig = np.load(tmp / (rate+'.npy'))
        delays = [lag(orig[k:k+144000], pcm[k:k+144000])
                  for k in (s*48000 for s in (10, 34, 58, 82))]
        ms = float(np.median(delays))/48
        p = subprocess.run([str(binary), str(wav)], text=True, capture_output=True,
                           check=True, timeout=90)
        d = delivery(p.stdout)
        times = [t for t, _, _ in d.beats]
        r = dict(samples=delays, delay_ms=ms, bpm=d.bpm_x100, count=len(times),
                 phase=phase(times), relative=phase(times, ms), pcm=sha(wav.read_bytes()))
        if refs:
            dat = refs / (name+'.DAT')
            ext = dat.with_suffix('.EXT').read_bytes()
            data = dat.read_bytes()
            require(name in tag(data, b'PPTH')[1].decode('utf-16-be'), 'DAT path')
            require(name in tag(ext, b'PPTH')[1].decode('utf-16-be'), 'EXT path')
            ref = read_reference(data, len(pcm), 48000)
            y = np.frombuffer(tag(ext, b'PWV3')[1], dtype='u1') & 31
            x = np.mean(pcm[:len(pcm)//320*320].reshape(-1, 320)**2, axis=1)**.25
            n = min(len(x), len(y))
            shifts = [alignment(a, b) for a, b in zip(np.array_split(x[:n], 4),
                                                      np.array_split(y[:n], 4))]
            r.update(dat=sha(data), ext=sha(ext), rb_bpm=ref.bpm_x100,
                     rb_count=len(ref.beats), rb_phase=phase(ref.beats),
                     rb_relative=phase(ref.beats, ms), pwv3=shifts)
        rows[name] = r
        print(name, {k: v for k, v in r.items() if k not in ('pcm','dat','ext')})
    Path('comparison.json' if refs else 'host.json').write_text(json.dumps(rows, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--generate', action='store_true')
    parser.add_argument('--refs', type=Path)
    args = parser.parse_args()
    if args.generate:
        generate()
    with tempfile.TemporaryDirectory() as work:
        measure(args.base, Path(work), args.refs)
