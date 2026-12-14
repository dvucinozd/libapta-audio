# SPDX-License-Identifier: Apache-2.0
"""Frozen S401 transfer. Read only audio members before scoring."""
import io
import json
from pathlib import Path
import sys
import tempfile
import wave
from zipfile import ZipFile

import numpy as np

from apta_s341 import require, sha, verify
from apta_s380_capture import estimate
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s398_capture import pack
from apta_s399_consensus import inputs, route
import apta_s401_local as local


def sources(folder):
    pins = bound(folder/'bindings',
                 '45244bc3daa382ea774aa0c936ba7aad7bddac8c74e52b08f4cc3701dfed0445')
    hashes = pins.decode().splitlines()
    require(len(hashes) == len(set(hashes)) == 80, 'packages')
    for i, digest in enumerate(hashes):
        with ZipFile(io.BytesIO(bound(folder/f'{i}.osz', digest))) as z:
            names = sorted((n for n in z.namelist()
                            if n.lower().endswith(('.mp3', '.ogg', '.osu'))),
                           key=lambda n: Path(n).suffix.lower())
            require(len(names) == 2 and names[1].lower().endswith('.osu'), 'members')
            if names[0].lower().endswith('.mp3'):
                yield digest, z, names


def quiet(power):
    starts = []
    for i in range(8, len(power)-11):
        floor = min(sum(power[i-8:i]), sum(power[i+4:i+12]))
        if floor > 0 and 2*sum(power[i:i+4]) <= floor*10**(-1.2):
            starts.append(i)
    return starts


def decision(p):
    vote = route(p)
    state = 'prior' if 'raw' in vote else 'proposal' if vote['bpm'] else 'absent'
    return state, vote.get('bpm') or next(iter(p['rates']), 0)


def capture(base, work):
    verify(base)
    bound(Path(local.__file__),
          '19afac5a0f5b68cd43e910d99c91518bb46f91030cdb890213e7844bbfc1ace4')
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    prior = json.loads(bound(base/'s390-20261214/capture.json',
                       '33dd298ef615e56adb5d1ba962a6a1267a33e0279799ba92fc3a905259485d05'))
    seen = {p['pcm'] for group in prior + inputs(base/'s398-20261214') for p in group}
    src, wav = work/'input.mp3', work/'input.wav'
    rows = []
    for digest, z, names in sources(base/'s402-20261214'):
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and 60*48000 <= n <= 600*48000,
                    'geometry')
            pcm = f.readframes(n)
        key = sha(pcm)
        require(len(pcm) == n*4 and key not in seen, 'short or repeated PCM')
        seen.add(key)
        samples = np.frombuffer(pcm, '<i2', count=n//48000*96000).reshape(-1, 96000)
        power = [float(np.mean(np.square(s, dtype=float))) for s in samples]
        del samples, pcm
        raw = run([base/'s356-20261213/control', wav]).stdout
        result = run([probe, wav])
        require(result.stdout == raw, 'control mismatch')
        bins = np.frombuffer(result.stderr, '<f4').reshape(-1, 2).astype(float)
        p = pack(key, n, raw.decode(), estimate(bins, n))
        state, rate = decision(p)
        rows.append(dict(**p, source=digest, n=n, quiet=quiet(power), state=state,
                         rate=rate, **local.inspect(bins, n, rate, 12)))
        print(len(rows), flush=True)
    require(len(rows) == 78, 'coverage')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        records = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
