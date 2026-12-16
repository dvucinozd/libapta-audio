# SPDX-License-Identifier: Apache-2.0
"""Replay opt-in native beat-only delivery against frozen S341 outputs."""
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s380_capture import stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s429_capture import identity, inputs
from apta_s430_capture import CORE, WAVE, archived

FEATURE = 'idf-apta-beat-only'
CHECK = """
        let wave = TestWave { beats: &result.screen.beats };
        for beat in &result.screen.beats {
            let line = if beat.phase == 0 { BAR_LINE } else { BEAT_LINE };
            assert_eq!(wave.grid(beat.time_ms.into()), line);
        }
        // The same renderer must continue highlighting imported downbeats.
        let imported = [ruzina_track_analysis::Beat { time_ms: 10, phase: 0, bpm_x100: 12000 }];
        assert_eq!(TestWave { beats: &imported }.grid(10), BAR_LINE);
"""


def build(base, work):
    stage_harness(base, work)
    manifest = work/'Cargo.toml'
    text = manifest.read_text()
    require(text.count('[features]') == 1, 'features')
    manifest.write_text(text.replace('[features]', '[features]\n'+FEATURE+'=[]'))
    bound(CORE/'apta_final.rs',
          'd8a831d1e7d6fd1541ca8d2c7f37657e73a1d3a67a85e4b84c1096342492aa4f')
    ui = bound(CORE/'slint_ui.rs',
               'a2f52df5f392e76325565fd52e45665720d5d51f84b7ede73bf4420f1309ee68').decode()
    start = ui.index('    fn grid(&self, at: i64) -> u16 {')
    method = ui[start:ui.index('    /// Whether the lane shades', start)]
    main = work/'src/main.rs'
    code = main.read_text()
    needle = 'assert_eq!(&*result.beats, &*result.screen.beats);'
    require(code.count(needle) == 1 and str(CORE/'apta_final.rs') in code, 'harness')
    code = code.replace('mod preview {', 'mod preview {\nuse ruzina_track_analysis::Beat;'
                        +WAVE+method+'}\n')
    main.write_text(code.replace(needle, needle+CHECK))
    binaries = []
    for mode in ('default', FEATURE):
        args = [] if mode == 'default' else ['--features', FEATURE]
        subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1', *args],
                       cwd=work, check=True, timeout=300)
        binaries.append(Path(shutil.copyfile(work/'target/release/wav-audit', work/mode)))
    return binaries


def sources(base, outputs, wav):
    for (m, old), frozen in zip(inputs(base), archived(base), strict=True):
        data = (outputs/'apta-1.1-acceptance-review/audio'/m['file']).read_bytes()
        require(identity(data, m) == frozen['pcm'] and old['raw'] == frozen['raw'], 'DJ')
        wav.write_bytes(data)
        yield 'dj', wav, old['raw']
    receipt = bound(outputs/'s341-wav-gap-20261213/candidate.txt',
                    'ce1146274244c2e4566c8af0d702db4e9cb54115ab930e1851b5539156915e78')
    for stage, digest in [(296, '27d520e694e61969103b83e9a29f25755749723bd7a112eb51848144caccb3f8'),
                          (301, 'f42607802558cbe8072361b8f6c7069e9a77326192b5082efc9feed99e4b5373')]:
        src, = outputs.glob(f's{stage}*/*.wav')
        bound(src, digest)
        raw, = ['track='+s for s in receipt.decode().split('track=') if s.startswith(src.stem+'\n')]
        yield str(stage), src, raw


def check(before, after):
    a, b = delivery(before), delivery(after)
    if not a.meter:
        require(before == after, 'unchanged route')
    require(not b.meter and b.bpm_x100 == a.bpm_x100 and
            b.beats == tuple((t, 65535, bpm) for t, _, bpm in a.beats), 'native parity')
    return Counter(songs=1, beats=len(a.beats), grids=int(bool(a.beats)),
                   bpm=int(bool(a.bpm_x100)), meters_removed=int(bool(a.meter)),
                   bars_removed=sum(p == 0 for _, p, _ in a.beats))


def capture(base, outputs, wav, binaries):
    groups = {}
    for i, (name, path, raw) in enumerate(sources(base, outputs, wav), 1):
        before, after = [run([exe, path]).stdout.decode() for exe in binaries]
        require(before == raw, 'default parity')
        groups.setdefault(name, Counter()).update(check(before, after))
        print(i, flush=True)
    require(groups['dj']['songs'] == 59 and groups['dj']['meters_removed'] == 15
            and all(groups[k]['meters_removed'] == 1 for k in ('296', '301')), 'coverage')
    return dict(binaries=[sha(p.read_bytes()) for p in binaries], groups=groups)


if __name__ == '__main__':
    base = Path(sys.argv[1])
    verify(base)
    binaries = build(base, Path('probe'))
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, Path(sys.argv[2]), Path(work)/'input.wav', binaries)
    with Path('report.json').open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
