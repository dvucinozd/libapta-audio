# SPDX-License-Identifier: Apache-2.0
"""Isolated Rust lag ablations on the original S341 envelope."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s406_capture import SCAN, build, capture, parse, peaks
from apta_s407_capture import baseline
from apta_s408_capture import packages
from apta_s409_capture import previous

ARMS = ('native', 'raw', 'center_prior', 'center')
BEFORE = """
let mut matrix = [[0.0f32; MAX_PHASE]; 4];
matrix[0] = *TRACE.lock().unwrap();
for j in MIN_LAG as usize..=MAX_LAG as usize {
    let bpm = BPM_PER_HOP / j as f32;
    let weight = prior((bpm * 1000.0) as u32);
    for (arm, offset) in [(1usize, 0.0), (3, mean)] {
        let (mut dot, mut left, mut right) = (0.0, 0.0, 0.0);
        for (x,y) in bins.iter().zip(&bins[j..]) {
            let a = x[2] - offset;
            let b = y[2] - offset;
            dot += a*b;
            left += a*a;
            right += b*b;
        }
        let norm = libm::sqrtf(left*right);
        let value = if norm > 0.0 { dot/norm } else { 0.0 };
        matrix[arm][j] = value;
        if arm == 1 { assert_eq!(value * weight, matrix[0][j]); }
    }
    matrix[2][j] = matrix[3][j] * weight;
    std::eprintln!("center {j} {} {}", matrix[2][j], matrix[3][j]);
}
"""
SEARCH = SCAN.replace('let scores = *TRACE.lock().unwrap();', '''
for (index, scores) in matrix.iter().enumerate() {
    std::eprintln!("arm {index} {}", scores.iter().copied().fold(0.0f32, f32::max) >= 0.14);
''')+'}\n'


def parse_matrix(data, old):
    native, centered, arms = [], [], []
    for line in data.splitlines(keepends=True):
        tag, *fields = line.decode().split()
        if tag == 'center':
            require(int(fields[0]) == len(centered)+19, 'lag')
            centered.append(list(map(float, fields[1:])))
        elif tag == 'arm':
            require(int(fields[0]) == len(arms) and fields[1] in ('true', 'false'), 'arm')
            arms.append(dict(admit=fields[1] == 'true', scans=[]))
        elif tag == 'scan':
            arms[-1]['scans'].append(list(map(int, fields)))
            if len(arms) == 1:
                native.append(line)
        else:
            native.append(line)
    record = parse(b''.join(native), old)
    require(len(centered) == 122 and len(arms) == 4 and arms[0]['admit'], 'geometry')
    for arm, scores in zip(arms, (record['weighted'], record['raw'], *zip(*centered)), strict=True):
        require([x[0] for x in arm['scans']] == peaks(scores)[:3], 'order')
        arm['scores'] = list(scores)
    return dict(pcm=old['pcm'], arms=dict(zip(ARMS, arms, strict=True)))


def execute(base, binary, work):
    controls = capture(base, binary, work, parser=parse_matrix)
    for p, r in zip(controls, baseline(base), strict=True):
        require(p['arms']['native']['scans'] == r['scans'] and
                p['arms']['native']['scores'] == r['weighted'] and
                p['arms']['raw']['scores'] == r['raw'], 'S406')
    prior = json.loads(bound(base/'s409-20261214/capture.json',
                       '4c18d7bf8521f3d71ab1722fb481dc0b512108fab672ac0815e10e4f9aaed57c'))
    src, wav = work/'source.mp3', work/'input.wav'
    rows = []
    for p, trace, (digest, z, names) in zip(previous(base), prior, packages(base), strict=True):
        require(digest == p['source'] and p['pcm'] == trace['pcm'], 'binding')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']) and
                    sha(f.readframes(p['n'])) == p['pcm'], 'PCM')
        result = run([binary, wav])
        require(result.stdout == p['raw'].encode(), 'S341')
        row = parse_matrix(result.stderr, trace)
        candidates = trace.get('candidates', p.get('candidates'))
        require([s[-1] for s in row['arms']['native']['scans']] ==
                [c['tempo'] for c in candidates], 'S409')
        rows.append(row)
        print('transfer', len(rows), flush=True)
    require(len(rows) == 103, 'coverage')
    return controls, rows


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'), scan=SEARCH, before_window=BEFORE)
    with tempfile.TemporaryDirectory() as work:
        result = execute(base, binary, Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
