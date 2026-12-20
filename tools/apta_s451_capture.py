# SPDX-License-Identifier: Apache-2.0
"""S451 private lag and phase capture, no timing references supplied to Rust."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import read, require, sample, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s405_trace import build, branch
from apta_s430_capture import CORE
from apta_s431_capture import GROUPS

DRUMS = '7b720343649918a65166cce4b96ae4ced11aec86f487b4c8e4469e94d346f448'
INPUTS = '49d811f414cb2121f4f03fbf538f8c91953932a382240c2509c029e8b94983b3'


def instrument(src, work):
    # The current consumer requires the later overview API. Use the S430
    # consumer only inside this diagnostic build of the older S350 harness.
    repo = CORE.parents[3]
    target = CORE/'apta_final.rs'
    commit = '05927a0c508ae174faeec6fb0b4ef05b589a0e6b'
    data = run(['git', '-C', repo, 'show', commit+':'+str(target.relative_to(repo))]).stdout
    require(sha(data) == '9d3bf100bc08ba379dd913b9396456142724bc2c4a4165f1ad521c8614bedd16',
            'S430 delivery source')
    local = work/'src/apta_final.rs'
    local.write_bytes(data)
    main = work/'src/main.rs'
    text = main.read_text()
    require(text.count(str(target)) == 1, 'consumer path')
    main.write_text(text.replace(str(target), str(local)))
    for needle, event in [
            ('if score > self.best.1 {', '"strength {} {}", first + i as u32, score'),
            ('if at < 1.2 || at < 0.60 * best {', '"support {} {}", at, best'),
            ('match choices {', '"choices {} {}", choices[0].is_some(), choices[1].is_some()')]:
        require(src.count(needle) == 1, 'trace insertion')
        src = src.replace(needle, 'std::eprintln!('+event+');\n        '+needle)
    return src


def sources(base, tmp):
    gt = base/'neural-reference-20261022'
    files = {r['track']: gt/'prepared-availability/audio'/r['file']
             for r in read(gt/'comparison-source-domain/inputs.private.json')['tracks']}
    wav = tmp/'input.wav'
    for group, stage in GROUPS:
        for row in read(base/f's350-20261213/{group}.json'):
            k = row['key']
            src = (base/f's{stage}-20261213/audio'/(k+'.wav') if stage else
                   files.get(k, base/'ballroom-development-20261022/prepared/audio'/(k+'.wav')))
            require(sample(src, wav, row['frames']) == row['pcm'], 'clip PCM')
            yield group, row, wav
    gmd = base/'s450-20261220'
    digests = json.loads(bound(gmd/'inputs.json', INPUTS))
    drums = json.loads(bound(gmd/'drums.json', DRUMS))
    for i, (row, digest) in enumerate(zip(drums, digests, strict=True)):
        src = gmd/f'input-{i}.wav'
        bound(src, digest)
        run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-threads', '1', '-i', src,
             '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getnframes() == row['n'] and sha(f.readframes(row['n'])) == row['pcm'], 'GMD PCM')
        yield 'drums', row, wav


def capture(base):
    verify(base)
    folder = Path('probe').resolve()
    probe = build(base, folder, transform=lambda src: instrument(src, folder))
    rows = []
    with tempfile.TemporaryDirectory() as work:
        for group, row, wav in sources(base, Path(work)):
            control = run([base/'s356-20261213/control', wav])
            observed = run([probe, wav])
            require(control.stdout == observed.stdout == row['raw'].encode(), 'output parity')
            lines = observed.stderr.decode().splitlines()
            route = branch(lines, row['raw'])
            rows.append(dict(group=group, pcm=row['pcm'], route=route, lines=lines))
            if len(rows) % 25 == 0:
                print(len(rows), flush=True)
    require(len(rows) == 756, 'coverage')
    with Path('trace.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)


if __name__ == '__main__':
    capture(Path(sys.argv[1]))
