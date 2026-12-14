# SPDX-License-Identifier: Apache-2.0
"""Rank S380 window clocks without reading reference tempos."""
import json
from pathlib import Path
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s380_capture import estimate
from apta_s381_capture import encode
from apta_s382_capture import run
from apta_s386_capture import bound, packages


def rank(windows):
    rows = np.asarray(windows, dtype=np.int64)
    require(rows.ndim == 2 and rows.shape[1] == 4 and 0 < len(rows) <= 197 and
            np.all((rows == 0) | ((rows >= 4000) & (rows <= 30000) & (rows % 25 == 0))),
            'window geometry')
    choices = []
    for v in np.unique(rows[rows > 0]):
        near = abs(rows-v)*100 <= v
        path = rows[near[:, 0], 0]
        best = (near[:, 1:]*[3, 2, 1]).max(axis=1)
        support = 4*len(path) + int(best.sum())
        if not len(path):
            idx = np.flatnonzero(best)
            path = rows[idx, 4-best[idx]]
        a = sorted(map(int, path))
        refined = (a[(len(a)-1)//2] + a[len(a)//2] + 1)//2
        choices.append((-support, int(v), refined))
    result = []
    for _, _, rate in sorted(choices):
        if all(100*max(rate, r) >= 105*min(rate, r) for r in result):
            result.append(rate)
            if len(result) == 3:
                break
    return result


def pack(pcm, n, raw, windows):
    fields = list(map(int, encode(n, windows).split()))[1:]
    require(len(fields) == 4*(1+(n-576000)//144000), 'window count')
    rows = [fields[i:i+4] for i in range(0, len(fields), 4)]
    return dict(pcm=pcm, raw=raw, windows=rows, rates=rank(rows))


def capture(base, work):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    wav = work/'input.wav'

    def process(n):
        raw = run([base/'s356-20261213/control', wav]).stdout
        result = run([probe, wav])
        require(result.stdout == raw, 'control mismatch')
        bins = np.frombuffer(result.stderr, '<f4').reshape(-1, 2).astype(float)
        return raw.decode(), estimate(bins, n)

    folder = base/'s386-20261214'
    prior = json.loads(bound(folder/'capture.json',
                       '7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62'))
    dance, full = [], []
    src = work/'input.mp3'
    for (digest, z, names), p in zip(packages(folder), prior, strict=True):
        require(digest == p['source'], 'source')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']) and
                    sha(f.readframes(p['n'])) == p['pcm'], 'PCM')
        raw, windows = process(p['n'])
        require(raw == p['raw'] if 'raw' in p else not delivery(raw).bpm_x100, 'S386 replay')
        dance.append(pack(p['pcm'], p['n'], raw, windows))
        print('dance', len(dance), flush=True)

    saved = json.loads(bound(base/'s380-20261214/capture.json',
                       '463f06d3b8df2392fcfd886ef85818e82218c09cf4d5e994593fc8f74b7f45d3'))
    cached = {r['pcm']: r['native'] for r in saved['full']}
    for _, item, r in songs(base):
        if delivery(r['raw']).bpm_x100:
            decode(item, r, wav)
            raw, windows = process(r['n'])
            require(raw == r['raw'], 'S356 replay')
        else:
            raw, windows = r['raw'], cached.pop(r['pcm'])
        full.append(pack(r['pcm'], r['n'], raw, windows))
        print('full', len(full), flush=True)
    require(not cached and (len(dance), len(full)) == (44, 119), 'coverage')
    return dance, full


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        records = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
