# SPDX-License-Identifier: Apache-2.0
"""Host-only paired delivery probe and four ordinal banks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from apta_s341 import require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s380_capture import stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s429_capture import identity, inputs

CORE = Path('/mnt/d/AI/ruzina-apta/firmware-idf/legacy-jc1060/rust-core/src')

CHECK = """
        let original = Delivery::new(identity, source.sample_rate, grid, check)?;
        let mut bare = grid;
        if let Some(g) = bare.grid.as_mut() { g.meter = None; }
        let plain = Delivery::new(identity, source.sample_rate, bare, check)?;
        assert_eq!(plain.screen.bpm, original.screen.bpm);
        assert!(plain.screen.meter.is_none());
        assert_eq!(plain.beats.len(), original.beats.len());
        assert_eq!(plain.geometry(), original.beats.len() as u32);
        assert_eq!(plain.beats, plain.screen.beats);
        let before = TestWave { beats: &original.screen.beats };
        let after = TestWave { beats: &plain.screen.beats };
        for (a, b) in original.beats.iter().zip(plain.beats.iter()) {
            assert_eq!((a.time_ms, a.bpm_x100), (b.time_ms, b.bpm_x100));
            assert_eq!(b.phase, UNKNOWN_BEAT_PHASE);
            assert_eq!(before.grid(a.time_ms.into()), if a.phase == 0 { BAR_LINE } else { BEAT_LINE });
            assert_eq!(after.grid(b.time_ms.into()), BEAT_LINE);
        }
        Ok(Some(original))
"""

WAVE = """
const BACKGROUND: u16 = 0;
const BAR_LINE: u16 = 1;
const BEAT_LINE: u16 = 2;
const LOOP_SHADE: u16 = 3;
struct TestWave<'a> { beats: &'a [Beat] }
impl TestWave<'_> {
    fn pixel_ms(&self, x: i64) -> i64 { x }
    fn shaded(&self, _: u32) -> bool { false }
"""


def build(base, work):
    stage_harness(base, work)
    path = CORE/'apta_final.rs'
    code = bound(path, '9d3bf100bc08ba379dd913b9396456142724bc2c4a4165f1ad521c8614bedd16').decode()
    ui = bound(CORE/'slint_ui.rs',
               'a2f52df5f392e76325565fd52e45665720d5d51f84b7ede73bf4420f1309ee68').decode()
    start = ui.index('    fn grid(&self, at: i64) -> u16 {')
    method = ui[start:ui.index('    /// Whether the lane shades', start)]
    needle = 'Delivery::new(identity, source.sample_rate, grid, check).map(Some)'
    main = work/'src/main.rs'
    src = main.read_text()
    require(code.count(needle) == src.count(str(path)) == 1, 'staging')
    main.write_text(src.replace(str(path), 'paired.rs'))
    (work/'src/preview').mkdir()
    (work/'src/preview/paired.rs').write_text(code.replace(needle, CHECK)+WAVE+method+'}\n')
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work/'target/release/wav-audit'


def banks(raw):
    d = delivery(raw)
    if not d.meter:
        return []
    require(d.meter == 4 and d.beats and all(p == (d.beats[0][1]+i) % 4
            for i, (_, p, _) in enumerate(d.beats)), 'ordinal sequence')
    return [[t for t, p, _ in d.beats if p == j] for j in range(4)]


def archived(base):
    return json.loads(bound(base/'s429-20261216/capture.json',
                      'c19458c1d2fff259cbb5d899e41d57a8fa30c3a63958ea7d7941cb5495756781'))


def capture(base, audio, wav, binary):
    result = []
    for (meta, old), row in zip(inputs(base), archived(base), strict=True):
        data = (audio/meta['file']).read_bytes()
        require(identity(data, meta) == row['pcm'], 'DJ PCM')
        wav.write_bytes(data)
        raw = run([binary, wav]).stdout.decode()
        require(raw == old['raw'] == row['raw'], 'DJ delivery')
        result.append(banks(raw))
        print(len(result), flush=True)
    return dict(dj=result, dat=[banks(r['raw']) for _, _, r in songs(base)])


if __name__ == '__main__':
    base = Path(sys.argv[1])
    verify(base)
    binary = build(base, Path('probe'))
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, Path(sys.argv[2]), Path(work)/'input.wav', binary)
    path = Path('banks.json')
    with path.open('x') as out:
        json.dump(result, out, allow_nan=False)
    print(sha(path.read_bytes()))
