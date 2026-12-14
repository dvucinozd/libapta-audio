# SPDX-License-Identifier: Apache-2.0
"""Frozen S381 transfer. Only rendered PCM enters S341."""
import argparse
import json
from pathlib import Path
from statistics import median
import subprocess
import tempfile
import wave
from zipfile import ZipFile

import numpy as np

from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s369_transfer import prior
from apta_s380_capture import estimate
from apta_s381_capture import encode


def members(source):
    require(sha(Path(source.filename).read_bytes()) ==
            '7b5c8956c4c0c3945c0de046d404e1dae46c33633b5b73156a3a7e7dfe670d2b', 'archive')
    names = sorted(n for n in source.namelist() if n.lower().endswith('.mid'))
    require(len(names) == len(set(names)) == 112, 'inventory')
    return names


def run(cmd, **kwargs):
    return subprocess.run(cmd, check=True, capture_output=True, timeout=90, **kwargs)


def detect(base, probe, candidate, wav, n):
    raw = run([base/'s356-20261213/control', wav]).stdout
    result = run([probe, wav])
    require(result.stdout == raw, 'control mismatch')
    if delivery(raw.decode()).bpm_x100:
        return dict(reason='bypass', raw=raw.decode())
    bins = np.frombuffer(result.stderr, '<f4').reshape(-1, 2).astype(float)
    windows = estimate(bins, n)
    rates = [w['path'] for w in windows if w['path']]
    reason, bpm = run([candidate], input=(encode(n, windows)+'\n').encode()).stdout.decode().split()
    require((4000 <= int(bpm) <= 30000) if reason == 'accepted' else
            (reason in ('path', 'rank', 'coverage', 'drift', 'octave', 'rival', 'empty')
             and bpm == '0'), 'decision')
    return dict(reason=reason, bpm=int(bpm), median=round(100*median(rates)) if rates else 0)


def capture(base, outputs, synth, source, tmp):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    candidate = base/'s381-20261214/candidate'
    bank = Path('/usr/share/sounds/sf2/TimGM6mb.sf2')
    for file, digest in [
        (bank, 'c5378b62028c920cb11e4803327983fee2f2cdff5dc89c708e39da417e51c854'),
        (probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887'),
        (candidate, '35bb39c7fcb126d643ae36e5639fc5f48e6bc3cdcfb7c5fa9f7aee670d7a1b8f'),
        (base/'s381-20261214/capture.json',
         'ece28926274fa5ea61557e5d5adf9398206c09fbede5991fc9658e9fac998fb7')]:
        require(sha(file.read_bytes()) == digest, 'binding')
    old = prior(base, outputs)
    old.update(r['pcm'] for r in read(base/'s381-20261214/capture.json'))
    rows, seen = [], set()
    midi, wav = tmp/'input.mid', tmp/'input.wav'
    for name in members(source):
        midi.write_bytes(source.read(name))
        wav.unlink(missing_ok=True)
        run([synth, '-ni', '-R0', '-C0', '-r48000', '-O', 's16', '-T', 'wav',
             '-F', wav, bank, midi])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and n > 0, 'render')
            pcm = f.readframes(n)
            require(len(pcm) == n*4, 'short read')
            digest = sha(pcm)
            del pcm
        require(digest not in old, 'prior overlap')
        row = dict(n=n, pcm=digest, source=sha(midi.read_bytes()))
        if not 60*48000 <= n <= 600*48000:
            row.update(reason='duration')
        elif digest in seen:
            row.update(reason='duplicate')
        else:
            row.update(detect(base, probe, candidate, wav, n))
        seen.add(digest)
        rows.append(row)
        print(len(rows), flush=True)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('base', 'outputs', 'synth', 'archive', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work, ZipFile(args.archive) as z:
        data = capture(args.base, args.outputs, args.synth.resolve(), z, Path(work))
    with args.output.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
