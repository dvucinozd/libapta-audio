# SPDX-License-Identifier: Apache-2.0
"""Audio-only test of alternating low/high attacks on S387 proposals."""
import argparse
import json
from pathlib import Path
import tempfile
import wave

import numpy as np

from apta_s341 import require, sha
from apta_s375_octave import bands
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s387_capture import packages


def contrast(window, bpm):
    x = np.minimum(window, 5*np.sqrt(np.mean(window**2, axis=0)))
    phase = np.exp(-2j*np.pi*np.arange(len(x))*bpm/12000)
    low, high = (phase @ x)/np.maximum(x.sum(0), 1e-12)
    return float(-(low*high.conjugate()).real/max(abs(low), abs(high), 1e-12))


def analyze(attacks, proposal):
    require(8000 <= proposal <= 9500 or 16000 <= proposal <= 19000, 'candidate range')
    fast = proposal >= 16000
    slow = proposal/(200 if fast else 100)
    quarters = []
    for part in np.array_split(attacks, 4):
        scores = []
        votes = [0, 0]
        for start in range(0, len(part)-1199, 300):
            window = part[start:start+1200]
            pair = [contrast(window, slow*k) for k in (1, 2)]
            scores.append(pair)
            for i in (0, 1):
                if pair[i] >= .08 and pair[i]-pair[1-i] >= .05:
                    votes[i] += 1
        direction = next((i for i in (0, 1) if 2*votes[i] > len(scores)), None)
        quarters.append(dict(scores=scores, votes=votes, direction=direction))
    opposite = sum(q['direction'] == 1-int(fast) for q in quarters)
    return dict(quarters=quarters, opposite=opposite, veto=opposite >= 3)


def diagnostic(pcm, proposal):
    changes = np.maximum(0, np.diff(bands(pcm), axis=0))
    return analyze(np.column_stack((changes[:, 0], changes[:, 4:7].mean(1))), proposal)


def baseline(folder):
    return json.loads(bound(folder/'capture.json',
                            '49bc5ee81c9eb1de1590a7ddeeb6283fcd56e94cdc114b78d99e1810aa75a8f0'))


def capture(folder, tmp):
    rows = []
    src, wav = tmp/'input.mp3', tmp/'input.wav'
    for (digest, z, names), p in zip(packages(folder), baseline(folder), strict=True):
        require(digest == p['source'], 'pairing')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']), 'geometry')
            pcm = f.readframes(p['n'])
        require(sha(pcm) == p['pcm'], 'PCM mismatch')
        if p['reason'] == 'bypass':
            result = dict(raw=p['raw'], veto=False)
        elif not p['paired']:
            result = dict(veto=False)
        else:
            result = diagnostic(pcm, p['paired'])
        rows.append(dict(pcm=p['pcm'], paired=0 if result['veto'] else p['paired'], **result))
        del pcm
        print(len(rows), flush=True)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.folder, Path(work))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
