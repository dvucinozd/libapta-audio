# SPDX-License-Identifier: Apache-2.0
"""S446 host replay of current native WAV delivery. No reference labels."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from apta_s341 import decode, require, sha, songs, verify
from apta_s380_capture import stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s429_capture import identity, inputs
from apta_s430_capture import CORE, archived
from apta_s432_beats import FEATURE, check


def build(base, work):
    for src, digest in (
        (CORE/'apta_final.rs', '55aa81719a21cdc7dcc802881b09c4a416dfe5deeb78d263646980a0d8ff25ae'),
        (CORE/'apta_overview.rs', 'a3041e124e8c8134700d98435ca4b804461e456083413be0c4d6a9c75eade2df'),
        (CORE.parent/'wav-kernels/src/lib.rs',
         '0afa6530b2849d75fb333c0f0e5e8153e317c0b9741ad93ef74507e5e22b42b0'),
    ):
        bound(src, digest)
    stage_harness(base, work)
    manifest = work/'Cargo.toml'
    manifest.write_text(manifest.read_text().replace(
        '[features]', '[features]\n'+FEATURE+'=[]\nidf-apta-overview=[]\nidf-apta-passive=[]'))
    main = work/'src/main.rs'
    code = main.read_text()
    for old, new in [
        ('mod preview {', f'#[path = "{CORE}/apta_overview.rs"] mod apta_overview;\nmod preview {{'),
        ('scanner, checked, size)?', 'scanner, checked, size, crate::apta_overview::Plan::for_load(false, false))?'),
        ('let hash = result.beats', '''
        let wave = &result.screen.overview;
        assert_eq!(wave.len(), crate::apta_overview::WIDTH);
        let fingerprint = wave.iter().flat_map(|c| c.peak.to_le_bytes())
            .fold(2166136261u32, |h,b| (h ^ u32::from(b)).wrapping_mul(16777619));
        eprintln!("{} {}", wave.len(), fingerprint);
        if result.screen.bpm.is_none() {
            assert!(result.beats.is_empty() && result.screen.meter.is_none());
            return Err(libapta::Error::NotAvailable);
        }
        let hash = result.beats'''),
        ('result.screen.bpm,', 'result.screen.bpm.unwrap(),'),
    ]:
        require(code.count(old) == 1, 'harness edit')
        code = code.replace(old, new)
    main.write_text(code)
    for mode in ('raw', 'published'):
        features = 'idf-apta-overview' + (','+FEATURE if mode == 'published' else '')
        subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1',
                        '--features', features], cwd=work, check=True, timeout=300)
        shutil.copy(work/'target/release/wav-audit', work/mode)


def sources(base, audio, wav):
    for (meta, old), frozen in zip(inputs(base), archived(base), strict=True):
        data = (audio/meta['file']).read_bytes()
        pcm = identity(data, meta)
        require(pcm == frozen['pcm'] and old['raw'] == frozen['raw'], 'DJ inventory')
        wav.write_bytes(data)
        del data
        yield 'dj', pcm, old['raw']
    for _, meta, row in songs(base):
        decode(meta, row, wav)
        yield 'dat', row['pcm'], row['raw']


def capture(base, audio, work):
    verify(base)
    hashes = [sha((work/m).read_bytes()) for m in ('raw', 'published')]
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp)/'input.wav'
        rows = []
        for i, (group, pcm, frozen) in enumerate(sources(base, audio, wav), 1):
            a, b = [run([work/m, wav]) for m in ('raw', 'published')]
            raw, published = a.stdout.decode(), b.stdout.decode()
            require(raw == frozen, f'baseline mismatch {i}')
            check(raw, published)
            require(a.stderr == b.stderr, 'wave parity')
            width, fingerprint = map(int, a.stderr.split())
            require(width == 466, 'width')
            rows.append(dict(group=group, pcm=pcm, raw=raw, published=published,
                             columns=width, fingerprint=fingerprint))
            print(i, flush=True)
        require(len(rows) == 178, 'coverage')
        return dict(binaries=hashes, rows=rows)


if __name__ == '__main__':
    root, audio, work = map(Path, sys.argv[1:])
    build(root, work)
    result = capture(root, audio, work)
    with Path('delivery.json').open('x') as out:
        json.dump(result, out, allow_nan=False)
