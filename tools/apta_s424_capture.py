# SPDX-License-Identifier: Apache-2.0
"""Replay a pinned S422 probe with four read-only quarter shadows."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s405_trace import build
from apta_s422_capture import inputs, transform
from apta_s423_capture import inputs as dj, identity


def stage(src):
    src = transform(src)
    for needle, extra in [
        ('let mean = bins.iter().map(|bin| bin[2]).sum::<f32>()',
         'ORIGINAL.with(|s| *s.borrow_mut() = bins.to_vec());'),
        ('return self.start_quarter(0)', 'shadows(self.fundamental_tempo)?;'),
    ]:
        require(src.count(needle) == 1, 'shadow site')
        if needle.startswith('return'):
            src = src.replace(needle, '{ '+extra+' '+needle+' }')
        else:
            src = src.replace(needle, extra+'\n        '+needle)
    return src+'\n'+Path(__file__).with_name('apta_s424_windows.rs').read_text()


def archived(base):
    for folder, digest in [
        ('s422-20261215', '8f19bd0d073d6e2cb7eacfddf184ce6ef8349f01edd8a501d18c1a2bf3cd847a'),
        ('s423-20261216', 'f49ee0b571cfd6eaf320c9296cca35246117cb17fcad66528abfb34496027518')
    ]:
        yield from json.loads(bound(base/folder/'capture.json', digest))


def sources(base, folder, work):
    wav = work/'input.wav'
    for p, pcm in inputs(base, work):
        require(sha(pcm) == p['pcm'], 'PCM')
        with wave.open(str(wav), 'wb') as f:
            f.setparams((2, 2, 48000, len(pcm)//4, 'NONE', 'not compressed'))
            f.writeframes(pcm)
        yield p['pcm'], wav
    for meta, _ in dj(base):
        data = (folder/meta['file']).read_bytes()
        wav.write_bytes(data)
        yield identity(data, meta), wav


def capture(base, folder, work, binary):
    verify(base)
    seen = set()
    with Path('capture.jsonl').open('x') as out:
        for old, (key, wav) in zip(archived(base), sources(base, folder, work), strict=True):
            require(old['pcm'] == key and key not in seen, 'identity')
            seen.add(key)
            result = run([binary, wav])
            lines = result.stderr.decode().splitlines()
            extra = [s for s in lines if s.startswith(('shadow ', 'candidate '))]
            require(result.stdout == old['raw'].encode() and
                    [s for s in lines if s not in extra] == old['lines'], 'replay')
            print(json.dumps([key, extra]), file=out, flush=True)
            print(len(seen), flush=True)
    require(len(seen) == 461, 'population')
    print(sha(Path('capture.jsonl').read_bytes()))


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'), transform=stage)
    with tempfile.TemporaryDirectory() as work:
        capture(base, Path(sys.argv[2]), Path(work), binary)
