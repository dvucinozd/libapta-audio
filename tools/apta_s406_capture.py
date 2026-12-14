# SPDX-License-Identifier: Apache-2.0
"""Native lag traces and private, read-only shadow frequency scans."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s380_capture import stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s404_quiet import HZ, audio, original


# Single-input harness, one process per WAV. Never compiled into the library.
SCAN = """
let scores = *TRACE.lock().unwrap();
let mut peaks: std::vec::Vec<_> = (MIN_LAG as usize..=MAX_LAG as usize)
    .filter(|&j| scores[j] > 0.0 &&
        (j == MIN_LAG as usize || scores[j] > scores[j-1]) &&
        (j == MAX_LAG as usize || scores[j] >= scores[j+1]))
    .collect();
peaks.sort_by(|&a, &b| scores[b].total_cmp(&scores[a]));
for lag in peaks.into_iter().take(3) {
    let center = self.written as f32 * 4.0 / lag as f32;
    let first = libm::ceilf(center * 0.975).max(1.0) as u32;
    let last = (center * 1.025) as u32;
    let mut at = first;
    let mut best = (0, 0.0);
    let mut noop = |_| Ok(());
    while at <= last {
        at += search(bins, at, last, Phase::Frequency, &mut best, 4, &mut noop)?;
    }
    let tempo = if best.0 == 0 { 0 } else {
        let frequency = refine_bin(bins, best.0, best.1, Phase::Frequency, &mut noop)?;
        let period = self.written as f64 * 4.0 / frequency;
        (f64::from(BPM_PER_HOP) / period * 1000.0 + 0.5) as u32
    };
    std::eprintln!("scan {lag} {first} {last} {} {tempo}", best.0);
}
"""


def build(base, work, *, scan=SCAN, before_window=''):
    stage_harness(base, work)
    path = work/'local/src/spectral_grid.rs'
    code = path.read_text().replace('use crate::{', '''extern crate std;
static TRACE: std::sync::Mutex<[f32; MAX_PHASE]> = std::sync::Mutex::new([0.0; MAX_PHASE]);
use crate::{''', 1)
    needle = 'scores[k] = dots[k] / libm::sqrtf(energy * rights[k]) * prior((bpm * 1000.0) as u32);'
    point = 'let centre = self.written as f32 * 4.0 / self.best.0 as f32;'
    require(code.count(needle) == code.count(point) == 1, 'source')
    if before_window:
        window = 'for (i, bin) in bins.iter_mut().enumerate() {'
        pos = code.index(window, code.index('let mean = bins.iter().map(|bin| bin[2])'))
        code = code[:pos]+before_window+code[pos:]
    path.write_text(code.replace(needle, needle+'''
        let j = first as usize + k;
        TRACE.lock().unwrap()[j] = scores[k];
        std::eprintln!("lag {j} {} {}", dots[k] / libm::sqrtf(energy * rights[k]), scores[k]);''')
                    .replace(point, scan+point))
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work/'target/release/wav-audit'


def peaks(values):
    require(all(map(math.isfinite, values)), 'nonfinite')
    indices = [i for i, v in enumerate(values) if v > 0 and
               (not i or v > values[i-1]) and (i+1 == len(values) or v >= values[i+1])]
    return [i+19 for i in sorted(indices, key=lambda i: -values[i])]


def previous(base):
    return json.loads(bound(base/'s405-20261214/capture.json',
                      '68e3b9178192ae68bb5eab807c932a68587c3016e4b42bfdd129040ff05990d6'))['prior']


def parse(data, old):
    raw, weighted, scans = [], [], []
    for line in data.decode().splitlines():
        kind, *fields = line.split()
        if kind == 'lag':
            j, a, b = fields
            require(int(j) == 19+len(raw), 'lag order')
            raw.append(float(a))
            weighted.append(float(b))
        else:
            require(kind == 'scan' and len(fields) == 5, 'trace')
            scans.append(list(map(int, fields)))
    require(len(raw) == 122 and scans and [s[0] for s in scans] == peaks(weighted)[:3],
            'peak order')
    lag, freq = old['lines'][:2]
    require(lag.startswith('lag ') and freq.startswith('frequency false ') and
            scans[0][0] == int(lag.split()[1]) and scans[0][-1] == int(freq.split()[2]) and
            weighted[scans[0][0]-19] == float(lag.split()[2]), 'S405 replay')
    peaks(raw)
    return dict(pcm=old['pcm'], raw=raw, weighted=weighted, scans=scans)


def capture(base, binary, work, *, parser=parse):
    verify(base)
    rows = []
    wav = work/'input.wav'
    inputs = audio(base, work, original(base), states=('prior',))
    for (p, pcm), old in zip(inputs, previous(base), strict=True):
        require(sha(pcm) == p['pcm'] == old['pcm'] and len(pcm) == old['n']*4, 'PCM')
        with wave.open(str(wav), 'wb') as f:
            f.setparams((2, 2, HZ, old['n'], 'NONE', 'not compressed'))
            f.writeframes(pcm)
        result = run([binary, wav])
        require(result.stdout == old['raw'].encode() == p['raw'].encode(), 'S341 bytes')
        rows.append(parser(result.stderr, old))
        print(len(rows), flush=True)
    require(len(rows) == 94, 'coverage')
    return rows


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'))
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, binary, Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
