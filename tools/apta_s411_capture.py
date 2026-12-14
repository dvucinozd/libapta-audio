# SPDX-License-Identifier: Apache-2.0
"""Run the native control first. Stage a Rust BPM-only retry outside the checkout."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s404_quiet import audio, original
from apta_s405_trace import branch, build
from apta_s406_capture import previous as controls
from apta_s408_capture import packages
from apta_s409_capture import previous


def centered(src):
    for needle, replacement in [
        ('self.stage = Stage::Lag(MIN_LAG);', '''
        let offset = bins.iter().map(|b| b[2]).sum::<f32>() / self.written as f32;
        for bin in bins.iter_mut() {
            bin[2] -= offset;
        }
        self.stage = Stage::Lag(MIN_LAG);'''),
        ('let mean = bins.iter().map(|bin| bin[2])', '''
        for bin in bins.iter_mut() {
            bin[2] = bin[0] + bin[1];
        }
        let mean = bins.iter().map(|bin| bin[2])'''),
        ('tempo_millibpm: tempo,\n            grid,', '''tempo_millibpm: tempo,
            grid: { let _ = grid; None },'''),
    ]:
        require(src.count(needle) == 1, 'staging point')
        src = src.replace(needle, replacement)
    return src


def frozen(base):
    return sum(json.loads(bound(base/'s410-20261214/capture.json',
                          'ff4683a927021ea1ac61e709d0e74da7eaa39ca8a323cda3b0cacdd54c3b6cca')), [])


def inputs(base, work):
    wav = work/'input.wav'
    for (p, pcm), old in zip(audio(base, work, original(base), states=('prior',)),
                             controls(base), strict=True):
        require(p['pcm'] == old['pcm'] == sha(pcm) and len(pcm) == old['n']*4, 'control PCM')
        with wave.open(str(wav), 'wb') as f:
            f.setparams((2, 2, 48000, old['n'], 'NONE', 'not compressed'))
            f.writeframes(pcm)
        yield old, wav
    src = work/'input.mp3'
    for p, (digest, z, names) in zip(previous(base), packages(base), strict=True):
        require(digest == p['source'], 'source')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']) and
                    sha(f.readframes(p['n'])) == p['pcm'], 'transfer PCM')
        yield p, wav


def route(raw, retry):
    if delivery(raw).bpm_x100:
        return dict(raw=raw, path='prior')
    require(raw.splitlines()[-1] == 'abstained', 'not an abstention')
    output, lines = retry()
    d = delivery(output)
    require(not d.beats and not d.meter, 'new grid or meter')
    if lines[-1] == 'phase false true':
        require(d.bpm_x100 > 0, 'missing tempo')
        path = 'resolved'
    else:
        path = branch(lines, output)
    return dict(raw=output, path=path, lines=lines)


def check(row, arm):
    if row['path'] == 'prior':
        return
    lines = row['lines']
    tag, lag, score = lines[0].split()
    lag = int(lag)
    require(tag == 'lag' and lag == arm['scans'][0][0] and
            float(score) == arm['scores'][lag-19], 'lag parity')
    if arm['admit']:
        require(lines[1] == f"frequency false {arm['scans'][0][-1]}", 'frequency parity')
    else:
        require(row['path'] == 'stop weak_lag', 'lag gate')


def capture(base, work, binary):
    verify(base)
    rows = []
    for (old, wav), p in zip(inputs(base, work), frozen(base), strict=True):
        raw = run([base/'s356-20261213/control', wav]).stdout.decode()
        require(old['pcm'] == p['pcm'] and old['raw'] == raw, 'native replay')

        def retry():
            result = run([binary, wav])
            return result.stdout.decode(), result.stderr.decode().splitlines()

        row = route(raw, retry)
        check(row, p['arms']['center_prior'])
        rows.append(dict(pcm=p['pcm'], **row))
        print(len(rows), flush=True)
    require(len(rows) == 197 and sum(r['path'] == 'prior' for r in rows) == 99, 'coverage')
    return rows


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'), transform=centered)
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, Path(work), binary)
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
