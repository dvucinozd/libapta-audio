# SPDX-License-Identifier: Apache-2.0
"""Bounded model batches and label-free S415 vote replay."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

from apta_s341 import require, sha
from apta_s366_capture import capture, decode_events
from apta_s370_phase import frozen
from apta_s386_capture import bound
from apta_s412_models import checked, WEIGHTS
from apta_s415_votes import inspect, MODELS
from apta_s416_capture import inputs, item


SETS = ('primary', 'challenge')


def rows():
    return json.loads(bound(Path('replay.json'), '3d3c7f3307b1d2199b3ccabc821c626f6fde20cd092b11fa9ecc5f94551402d8'))


def selected(data=None):
    return [i for i, p in enumerate(rows() if data is None else data) if any(p.get(k) for k in SETS)]


def features(base, mount, start, *, reader=rows, sources=inputs):
    data = reader()
    indices = selected(data)
    require(start in range(0, len(indices), 8), 'batch')
    subset = indices[start:start+8]
    dest = Path(f'batch{start}')
    with tempfile.TemporaryDirectory(dir=mount) as tmp:
        def entries(base):
            for i, (_, old, z, names) in enumerate(sources(base)):
                if i in subset:
                    yield i, *item(Path(tmp)/'input.mp3', old, z.read(names[0]))
        capture(base, dest, entries)
    bound(dest/'weights.json', WEIGHTS)
    require(len(list(dest.glob('*.json'))) == len(subset)+1, 'batch coverage')
    for j, i in enumerate(subset):
        checked(dest, j, data[i]['pcm'])


def events(*, reader=rows):
    data = reader()
    dest = Path('features')
    dest.mkdir()
    for pos, i in enumerate(selected(data)):
        folder = Path(f'batch{pos-pos%8}')
        bound(folder/'weights.json', WEIGHTS)
        for ext in ('.npy', '.json'):
            shutil.copyfile(folder/f'{pos%8}{ext}', dest/f'{pos}{ext}')
        checked(dest, pos, data[i]['pcm'])
    shutil.copyfile('batch0/weights.json', dest/'weights.json')
    decode_events(dest, Path('events'), len(selected(data)))


def votes(digest, *, reader=rows):
    data = reader()
    indices = selected(data)
    cases = frozen(Path.cwd(), digest, len(indices))
    bound(Path('events/weights.json'), WEIGHTS)
    output = []
    for i, case in zip(indices, cases, strict=True):
        p = data[i]
        require(p['pcm'] == case['pcm'], 'event pairing')
        streams = [case[k][0] for k in MODELS]
        results = {k: inspect(streams, p['n']/48000, p[k]/100) for k in SETS if p.get(k)}
        output.append(dict(pcm=p['pcm'], results=results))
    return output


if __name__ == '__main__':
    stage = sys.argv[1]
    if stage == 'features':
        features(Path(sys.argv[2]), Path(sys.argv[3]).resolve(), int(sys.argv[4]))
    elif stage == 'events':
        events()
    else:
        require(stage == 'votes', 'stage')
        result = votes(sys.argv[2])
        path = Path('votes.json')
        with path.open('x') as out:
            json.dump(result, out, allow_nan=False)
        print(sha(path.read_bytes()))
