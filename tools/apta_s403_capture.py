# SPDX-License-Identifier: Apache-2.0
"""Doubled support on archived proposals and paired controls, without maps."""
import json
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s380_capture import estimate
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s390_capture import packages, transfer
from apta_s398_capture import pack
from apta_s400_changes import records
import apta_s401_local as local
from apta_s402_capture import decision


def support(rows, rate):
    target = 2*rate
    require(rows and all(len(row) <= 3 for row in rows), 'peak geometry')
    hits = sum(any(x and abs(x-target)*100 <= target for x in row) for row in rows)
    return dict(hits=hits, total=len(rows), flag=bool(hits))


def measure(p, peaks):
    state, rate = decision(p)
    require(peaks is not None or state != 'proposal', 'missing proposal')
    if peaks is not None:
        require((len(peaks)+2)//3 == len(p['windows']), 'hop mismatch')
    return dict(state=state, rate=rate, reachable=0 < rate <= 15000,
                path_peaks=support([w[1:] for w in p['windows']], rate),
                local=None if peaks is None else support(peaks, rate))


def paired(base):
    return json.loads(bound(base/'s390-20261214/capture.json',
                      '33dd298ef615e56adb5d1ba962a6a1267a33e0279799ba92fc3a905259485d05'))


def archives(base):
    data, _ = records(base)
    peaks = json.loads(bound(base/'s401-20261214/capture.json',
                       'bfb7615ecf5f71abf8a5c6bc2c35af2d7a878feefc3c7caa3c76c51fca105ddd'))
    discovery = json.loads(bound(base/'s402-20261214/capture.json',
                           '94cbcbd54460a073c0b6e2b7d2896e073478d2813df966f4f2883ab1739832f4'))
    require(len(peaks) == 14, 'S401 coverage')
    for p in sum(data, []):
        if p['pcm'] in peaks:
            p['peaks'] = peaks.pop(p['pcm'])['12']['peaks']
    require(not peaks, 'S401 pairing')
    return data + [discovery]


def capture(base, work):
    verify(base)
    bound(Path(local.__file__),
          '19afac5a0f5b68cd43e910d99c91518bb46f91030cdb890213e7844bbfc1ace4')
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    src, wav = work/'input.mp3', work/'input.wav'
    groups = archives(base)
    for old, sources in zip(paired(base), (packages(base/'s387-20261214'),
                                           transfer(base/'s390-20261214')), strict=True):
        group = []
        for prior, (digest, z, names) in zip(old, sources, strict=True):
            require(prior['source'] == digest, 'package')
            src.write_bytes(z.read(names[0]))
            run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
                 '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
                 '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
            n = prior['n']
            with wave.open(str(wav)) as f:
                require(f.getparams()[:4] == (2, 2, 48000, n) and
                        sha(f.readframes(n)) == prior['pcm'], 'PCM')
            raw = run([base/'s356-20261213/control', wav]).stdout
            result = run([probe, wav])
            require(result.stdout == raw, 'control mismatch')
            require(raw.decode() == prior['raw'] if 'raw' in prior else
                    not delivery(raw.decode()).bpm_x100, 'prior decision')
            bins = np.frombuffer(result.stderr, '<f4').reshape(-1, 2).astype(float)
            p = pack(prior['pcm'], n, raw.decode(), estimate(bins, n))
            p['peaks'] = local.inspect(bins, n, decision(p)[1], 12)['peaks']
            group.append(p)
            print(len(groups), len(group), flush=True)
        groups.append(group)
    require(list(map(len, groups)) == [44, 119, 78, 32, 26] and
            len({p['pcm'] for p in sum(groups, [])}) == 299, 'coverage')
    return [[dict(**p, test=measure(p, p.get('peaks'))) for p in g] for g in groups]


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
