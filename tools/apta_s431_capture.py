# SPDX-License-Identifier: Apache-2.0
"""Staged native bar suppression on pinned PCM. No reference clocks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from apta_s341 import decode, read, require, sample, sha, songs, verify
from apta_s341_audit import delivery
from apta_s380_capture import stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s429_capture import identity, inputs
from apta_s430_capture import archived

GROUPS = [('new', 349), ('last', 348), ('prior', 347), ('old', None)]


def build(base, work):
    stage_harness(base, work)
    path = work/'local/src/spectral_grid.rs'
    code = path.read_text().replace('use crate::{', 'extern crate std;\nuse crate::{', 1)
    needle = 'Ok(SteadyGrid { grid, meter })'
    require(code.count(needle) == 1, 'insertion')
    code = code.replace(needle, '''let meter = if let Some(m) = meter {
            let votes = meter_votes(strength, m.numerator as usize,
                                    m.downbeat_ordinal as usize, check)?;
            std::eprintln!("votes {votes}");
            if votes >= 3 { Some(m) } else { None }
        } else { None };
        '''+needle)
    path.write_text(code+'\n'+Path(__file__).with_name('apta_s431_policy.rs').read_text())
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work/'target/release/wav-audit'


def validate(raw, after, votes):
    a, b = delivery(raw), delivery(after)
    require(a.meter in (3, 4) and a.beats and votes in range(5), 'meter')
    if votes >= 3:
        require(raw == after, 'retained output')
    else:
        require(b.meter == 0 and b.bpm_x100 == a.bpm_x100 and
                b.beats == tuple((t, 65535, bpm) for t, _, bpm in a.beats), 'grid parity')


def sources(base, outputs, wav):
    for (m, old), frozen in zip(inputs(base), archived(base), strict=True):
        if delivery(old['raw']).meter:
            data = (outputs/'apta-1.1-acceptance-review/audio'/m['file']).read_bytes()
            require(identity(data, m) == frozen['pcm'], 'DJ PCM')
            wav.write_bytes(data)
            yield 'dj', old['raw'], wav
    for _, m, old in songs(base):
        if delivery(old['raw']).meter:
            decode(m, old, wav)
            yield 'dat', old['raw'], wav
    gt = base/'neural-reference-20261022'
    files = {r['track']: gt/'prepared-availability/audio'/r['file']
             for r in read(gt/'comparison-source-domain/inputs.private.json')['tracks']}
    for group, stage in GROUPS:
        for r in read(base/f's350-20261213/{group}.json'):
            if delivery(r['raw']).meter:
                k = r['key']
                src = (base/f's{stage}-20261213/audio'/(k+'.wav') if stage else
                       files.get(k, base/'ballroom-development-20261022/prepared/audio'/(k+'.wav')))
                require(sample(src, wav, r['frames']) == r['pcm'], 'clip PCM')
                yield group, r['raw'], wav
    receipt = bound(outputs/'s341-wav-gap-20261213/candidate.txt',
                    'ce1146274244c2e4566c8af0d702db4e9cb54115ab930e1851b5539156915e78')
    for stage, digest in [(296, '27d520e694e61969103b83e9a29f25755749723bd7a112eb51848144caccb3f8'),
                          (301, 'f42607802558cbe8072361b8f6c7069e9a77326192b5082efc9feed99e4b5373')]:
        src, = outputs.glob(f's{stage}*/*.wav')
        bound(src, digest)
        raw, = ['track='+s for s in receipt.decode().split('track=') if s.startswith(src.stem+'\n')]
        yield str(stage), raw, src


def capture(base, outputs, wav, binary):
    rows = []
    for group, raw, path in sources(base, outputs, wav):
        result = run([binary, path])
        kind, value = result.stderr.decode().split()
        require(kind == 'votes', 'trace')
        after = result.stdout.decode()
        validate(raw, after, int(value))
        rows.append(dict(group=group, before=sha(raw.encode()), after=after, votes=int(value)))
        print(len(rows), flush=True)
    require(len(rows) == 237, 'coverage')
    return rows


if __name__ == '__main__':
    base = Path(sys.argv[1])
    verify(base)
    binary = build(base, Path('probe'))
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, Path(sys.argv[2]), Path(work)/'input.wav', binary)
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print(sha(path.read_bytes()))
