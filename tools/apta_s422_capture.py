# SPDX-License-Identifier: Apache-2.0
"""Partial-quarter Rust experiment on identical S420 PCM without references."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s404_quiet import audio, original
from apta_s405_trace import build
from apta_s408_capture import packages
from apta_s409_capture import previous


def transform(src):
    for reason in ('quarter_range', 'quarter_edge', 'quarter_energy'):
        needle = f'std::eprintln!("stop {reason}");\n            return Err(Error::NotAvailable);'
        require(src.count(needle) == 1, 'quarter gate')
        src = src.replace(needle, f'std::eprintln!("skip {{quarter}} {reason}");\n'
                          '            return self.advance_quarter(quarter);')
    needle = '        if quarter < 3 {'
    require(src.count(needle) == 1, 'advance')
    src = src.replace(needle, '''        self.advance_quarter(quarter)
    }

    fn advance_quarter(&mut self, quarter: u8) -> Fallible<(), Error> {
        if quarter < 3 {''')
    needle = 'let tempo = agreed_tempo(self.quarter_tempi)?;'
    require(src.count(needle) == 1, 'agreement')
    src = src.replace(needle, '''let tempo = if self.quarter_tempi.contains(&0.0) {
            if !partial_agreement(self.quarter_tempi) {
                return Err(Error::NotAvailable);
            }
            std::eprintln!("partial {}", self.fundamental_tempo);
            self.fundamental_tempo
        } else {
            agreed_tempo(self.quarter_tempi)?
        };''')
    return src+'\n'+Path(__file__).with_name('apta_s422_partial.rs').read_text()


def inputs(base, work):
    yield from audio(base, work, original(base), states=('prior', 'absent', 'proposal'))
    src, wav = work/'src.mp3', work/'src.wav'
    for p, (digest, z, names) in zip(previous(base), packages(base), strict=True):
        require(p['source'] == digest, 'source')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']), 'format')
            yield p, f.readframes(p['n'])


def check(raw, output, lines):
    before, after = delivery(raw), delivery(output)
    partial = [s for s in lines if s.startswith('partial ')]
    if before.bpm_x100:
        require(output == raw and not partial, 'prior changed')
        return 'prior'
    require(not after.beats and not after.meter, 'extra grid or meter')
    if not after.bpm_x100:
        require(raw == output and not partial, 'unexpected abstention')
        return 'absent'
    first, = [s.split()[-1] for s in lines if s.startswith('frequency false ')]
    require(partial == ['partial '+first] and lines[-1] == 'agreed '+first and
            abs(after.bpm_x100*10-int(first)) <= 5, 'first tempo')
    return 'added'


def capture(base, work, binary):
    verify(base)
    wav = work/'input.wav'
    rows = []
    for p, pcm in inputs(base, work):
        require(sha(pcm) == p['pcm'] and len(pcm) % 4 == 0, 'PCM')
        with wave.open(str(wav), 'wb') as f:
            f.setparams((2, 2, 48000, len(pcm)//4, 'NONE', 'not compressed'))
            f.writeframes(pcm)
        result = run([binary, wav])
        raw, lines = result.stdout.decode(), result.stderr.decode().splitlines()
        state = check(p['raw'], raw, lines)
        rows.append(dict(pcm=p['pcm'], raw=raw, lines=lines, state=state))
        print(len(rows), flush=True)
    require(len(rows) == len({p['pcm'] for p in rows}) == 402 and
            sum(p['state'] == 'prior' for p in rows) == 99, 'population')
    return rows


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'), transform=transform)
    with tempfile.TemporaryDirectory() as work:
        data = capture(base, Path(work), binary)
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False)
    print(sha(path.read_bytes()))
