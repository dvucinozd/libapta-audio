# SPDX-License-Identifier: Apache-2.0
"""Capture development-only downbeats on the S356 PCM, without bar labels."""
import argparse
import ctypes
import gc
import json
from pathlib import Path
import tempfile

import numpy as np

from apta_s341 import decode, read, require, sha, songs, verify


def cohort(base):
    scores = read(base / 's356-20261213/scored.json')
    rows = [(i, item, row) for (i, item, row), s in zip(songs(base), scores, strict=True)
            if s['raw']['passed'] and s['raw']['m']]
    require(len(rows) == 17, 'coverage')
    return rows


def capture(base, output, select=cohort):
    import torch
    from beat_this.inference import Audio2Beats
    from madmom.features.downbeats import RNNDownBeatProcessor
    from madmom.models import DOWNBEATS_BLSTM
    verify(base)
    torch.set_num_threads(1)
    checkpoint = base / 'neural-reference-20261022/final0.ckpt'
    require(sha(checkpoint.read_bytes()) ==
            '8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331', 'checkpoint')
    weights = [sha(Path(p).read_bytes()) for p in DOWNBEATS_BLSTM]
    require(len(weights) == 8, 'ensemble')
    model = Audio2Beats(checkpoint_path=str(checkpoint), device='cpu', dbn=False)
    rnn = RNNDownBeatProcessor()
    output.mkdir()
    with tempfile.TemporaryDirectory() as work, torch.inference_mode():
        wav = Path(work) / 'input.wav'
        for j, (_, item, row) in enumerate(select(base)):
            pcm = decode(item, row, wav)
            x = np.frombuffer(pcm, '<i2').reshape(-1, 2).astype(np.float32)/32768
            beats, bars = model(x, 48000)
            del x, pcm
            activations = rnn(str(wav))
            gc.collect()
            ctypes.CDLL(None).malloc_trim(0)
            np.save(output / f'{j}.npy', np.asarray(activations))
            del activations
            gc.collect()
            ctypes.CDLL(None).malloc_trim(0)
            result = dict(pcm=row['pcm'], beat_this=[beats.tolist(), bars.tolist()],
                          activation=sha((output / f'{j}.npy').read_bytes()))
            (output / f'{j}.json').write_text(json.dumps(result, allow_nan=False))
            print(j+1, flush=True)
    (output / 'weights.json').write_text(json.dumps(weights))


def decode_events(folder, output, count=17):
    from madmom.features.downbeats import DBNDownBeatTrackingProcessor
    dbn = DBNDownBeatTrackingProcessor(beats_per_bar=[3, 4], fps=100)
    output.mkdir()
    for j in range(count):
        result = read(folder / f'{j}.json')
        path = folder / f'{j}.npy'
        require(sha(path.read_bytes()) == result.pop('activation'), 'activation changed')
        events = dbn(np.load(path, allow_pickle=False))
        result['madmom'] = [events[:, 0].tolist(), events[events[:, 1] == 1, 0].tolist()]
        (output / f'{j}.json').write_text(json.dumps(result, allow_nan=False))
        print(j+1, flush=True)
    (output / 'weights.json').write_bytes((folder / 'weights.json').read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--activations', type=Path)
    args = parser.parse_args()
    if args.activations:
        decode_events(args.activations, args.output)
    else:
        capture(args.base, args.output)
