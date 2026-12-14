# SPDX-License-Identifier: Apache-2.0
"""Private S341 Rust envelope capture and host-only S374 path comparison."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import wave

import numpy as np

from apta_s341 import decode, require, sha, songs, verify
from apta_s341_audit import delivery, flux
from apta_s373_capture import archive, DIGEST
import apta_s374_tempo as tempo
from apta_s375_octave import extract
from apta_s377_stability import previous


def stage_harness(base, work):
    harness = base / 's350-20261213'
    work.mkdir()
    for name, digest in [
        ('src/main.rs', '9a87c2aceb832933594632e92f806d21a7c4357ba11cfb09327ebf443175790a'),
        ('Cargo.toml', 'c2c137a657402f7a4610b746f1f4aef78f8edf47f1a512c039bef8248a0ec03a'),
        ('Cargo.lock', '5eb13c702e6465915962892f936cbe0a87b0b4df7f54c9b7499c6f866f279bfe'),
    ]:
        data = (harness / name).read_bytes()
        require(sha(data) == digest, 'changed harness')
        (work / name).parent.mkdir(exist_ok=True)
        (work / name).write_bytes(data)
    rust = Path(__file__).resolve().parents[1] / 'rust'
    shutil.copytree(rust / 'src', work / 'local/src')
    shutil.copyfile(rust / 'Cargo.toml', work / 'local/Cargo.toml')
    path = work / 'local/src/spectral_grid.rs'
    code = path.read_text()
    require(sha(code.encode()) == 'a83749b80ada2271847f15b622ae5c91b30a55fe3023ea412d25bb20109a8fd0',
            'changed grid source')


def build(base, work):
    stage_harness(base, work)
    path = work/'local/src/spectral_grid.rs'
    code = path.read_text()
    needle = 'if self.written < 4 * MAX_PHASE {'
    require(code.count(needle) == 1, 'instrumentation point')
    dump = """
        {
            use std::io::Write;
            let mut out = std::io::BufWriter::new(std::io::stderr().lock());
            for bin in &self.bins.as_ref()[..self.written] {
                out.write_all(&bin[0].to_le_bytes()).unwrap();
                out.write_all(&bin[1].to_le_bytes()).unwrap();
            }
            out.flush().unwrap();
        }
    """
    code = code.replace('use crate::{', 'extern crate std;\nuse crate::{', 1)
    path.write_text(code.replace(needle, dump+needle))
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work/'target/release/wav-audit'


def native_evidence(x):
    z = np.clip((x-x.mean(0))/np.maximum(x.std(0), 1e-12), -3, 3)
    z -= z.mean(0)
    ac = np.zeros(564)
    for channel, weight in zip(z.T, (.7, .3), strict=True):
        ac += weight*np.correlate(channel, channel, 'full')[len(x)-1:len(x)+563]
    ac /= len(x)-np.arange(564)
    return sum(w*np.interp(5625*k/tempo.RATES, np.arange(564), ac)
               for k, w in enumerate((.4, .25, .1, .25), 1))


def estimate(bins, frames):
    require(bins.shape == (frames//512+1, 2) and np.isfinite(bins).all(), 'bin geometry')
    env = np.column_stack(((10*bins[:, 0]+203*bins[:, 1])/213, bins[:, 0]))
    rows, run = [], []
    edges = tempo.transitions()

    def finish():
        for r, rate in zip(rows[len(rows)-len(run):], tempo.decode_run(run, edges), strict=True):
            r['path'] = rate
        run.clear()

    for start in range(0, frames-12*48000+1, 3*48000):
        e = native_evidence(env[(start+511)//512:(start+12*48000+511)//512])
        if e.max() < .10:
            finish()
            rows.append(dict(peaks=[], path=None))
        else:
            run.append(e+tempo.PRIOR)
            rows.append(dict(peaks=tempo.peaks(run[-1])))
    finish()
    return rows


def compare(binary, wav, r, python_windows, old):
    require(r['pcm'] == old['pcm'], 'wrong track')
    start = time.perf_counter()
    proc = subprocess.run([binary, wav], check=True, capture_output=True, timeout=90)
    require(proc.stdout.decode() == r['raw'], 'changed S341 result')
    bins = np.frombuffer(proc.stderr, dtype='<f4').reshape(-1, 2).astype(float)
    elapsed = time.perf_counter()-start
    start = time.perf_counter()
    native = estimate(bins, r['n'])
    seconds = time.perf_counter()-start
    require(len(native) == len(python_windows), 'window count')
    if 'paths' in old:
        require([w['path'] for w in python_windows] == old['paths'], 'S374 mismatch')
    return dict(pcm=r['pcm'], native=native, original=python_windows, size=bins.size*4,
                harness_s=elapsed, tracker_s=seconds)


def capture(base, work, binary):
    verify(base)
    require(sha(Path(tempo.__file__).read_text().encode()) ==
            'eb2ed18ffe30b1956657ba53db1fe5e56464578e4ac612d1be851172e6322bfc', 'S374 code')
    data = (base/'s374-20261214/capture.json').read_bytes()
    require(sha(data) == '9f7cb3dbd6db8a24d37bd7aa340317f976e845e77469cde8a34ed741b249e010',
            'S374 capture')
    wav = work/'input.wav'
    original, old = json.loads(data), previous(base)
    grouped = {}
    for name in tempo.HASHES:
        folder = base/('s373-20261214' if name == 'live' else 's369-20261214')
        source = (archive(folder/'audio.zip', 'ccd7f437024807b1a52c0818aa0b7f06')
                  if name == 'live' else archive(folder/(name+'.zip'), DIGEST[name]))
        rows = [r for r in tempo.inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
        grouped[name] = []
        with source as z:
            for r, prev, py in zip(rows, old[name], original[name], strict=True):
                pcm = extract(z, r['path'])
                require(sha(pcm) == r['pcm'] == py['pcm'], 'PCM mismatch')
                with wave.open(str(wav), 'wb') as out:
                    out.setparams((2, 2, 48000, r['n'], 'NONE', 'none'))
                    out.writeframes(pcm)
                del pcm
                grouped[name].append(compare(binary, wav, r, py['windows'], prev))
                print(name, len(grouped[name]), flush=True)
    grouped['full'] = []
    for (_, item, r), prev in zip(songs(base), old['full'], strict=True):
        if delivery(r['raw']).bpm_x100:
            continue
        pcm = decode(item, r, wav)
        py = tempo.estimate(flux(pcm), r['n'])
        del pcm
        grouped['full'].append(compare(binary, wav, r, py, prev))
        print('full', len(grouped['full']), flush=True)
    require([len(v) for v in grouped.values()] == [34, 18, 20, 58], 'coverage')
    return grouped


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        records = capture(args.base, Path(work), build(args.base, Path('probe').resolve()))
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(sha(args.output.read_bytes()))
