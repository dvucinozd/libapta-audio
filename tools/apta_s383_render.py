# SPDX-License-Identifier: Apache-2.0
"""Recover onset envelopes from exact S382 renders without using BPM decisions."""
import argparse
import json
from pathlib import Path
import tempfile
import wave
from zipfile import ZipFile

import numpy as np

from apta_s341 import require, sha
from apta_s382_capture import members, run


def inventory(folder):
    data = (folder/'capture.json').read_bytes()
    require(sha(data) == '3b0891dcc9c538fd4f681601eb0ecc9dcdc1e399cbf20fa64509201e09bcede2',
            'S382 predictions')
    return json.loads(data)


def onset(pcm):
    x = np.frombuffer(pcm, '<i2').reshape(-1, 2)
    rms = []
    for i in range(0, len(x)//480*480, 480*1000):
        part = x[i:min(i+480*1000, len(x)//480*480)].mean(axis=1)
        rms.append(np.sqrt(np.mean(part.reshape(-1, 480)**2, axis=1)))
    return np.maximum(0, np.diff(np.log1p(np.concatenate(rms)), prepend=0))


def render(folder, tmp, source):
    synth = folder/'synth/usr/bin/fluidsynth'
    bank = Path('/usr/share/sounds/sf2/TimGM6mb.sf2')
    require(sha(synth.read_bytes()) ==
            '7a1c066c88e882fa885f2e6eda0eec033ef26d261a2a96a18b269fa974fd3e91', 'synth')
    require(sha(bank.read_bytes()) ==
            'c5378b62028c920cb11e4803327983fee2f2cdff5dc89c708e39da417e51c854', 'bank')
    midi, wav = tmp/'input.mid', tmp/'input.wav'
    rows = []
    for name, row in zip(members(source), inventory(folder), strict=True):
        if row['reason'] in ('duration', 'duplicate'):
            continue
        data = source.read(name)
        require(sha(data) == row['source'], 'source')
        midi.write_bytes(data)
        wav.unlink(missing_ok=True)
        run([synth, '-ni', '-R0', '-C0', '-r48000', '-O', 's16', '-T', 'wav',
             '-F', wav, bank, midi])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, row['n']), 'geometry')
            pcm = f.readframes(row['n'])
        require(sha(pcm) == row['pcm'], 'PCM mismatch')
        rows.append(dict(pcm=row['pcm'], onset=onset(pcm).tolist()))
        del pcm
        print(len(rows), flush=True)
    require(len(rows) == 107, 'coverage')
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work, ZipFile(args.folder/'source.zip') as archive:
        records = render(args.folder, Path(work), archive)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
