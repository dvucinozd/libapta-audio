# SPDX-License-Identifier: Apache-2.0
"""Private shadow measurements on native S406 candidates."""
import json
import math
from pathlib import Path
import sys
import tempfile

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s406_capture import SCAN, build, capture, parse


POWER = """
    let norm = |slice: &[[f32; 3]], peak: f32| {
        let energy = slice.iter().map(|b| b[2]*b[2]).sum::<f32>();
        if energy > 0.0 { 2.0 * peak / (slice.len() as f32 * energy) } else { 0.0 }
    };
    std::eprintln!("full {lag} {}", norm(bins, best.1));
    let mut tempi = [0.0; 4];
    let mut supported = true;
    for q in 0..4 {
        let part = quarter_bins(bins, q);
        let len = part.len() as f64;
        let mid = f64::from(tempo) * (len * 4.0) / (1000.0 * f64::from(BPM_PER_HOP));
        let lo = libm::ceil(mid * 0.99) as u32;
        let hi = (mid * 1.01) as u32;
        let mut i = lo;
        let mut peak = (0, 0.0);
        while i <= hi && i > 0 {
            i += search(part, i, hi, Phase::Quarter, &mut peak, 4, &mut noop)?;
        }
        let power = norm(part, peak.1);
        let interior = peak.0 > lo && peak.0 < hi;
        let energy = part.iter().map(|b| b[2]*b[2]).sum::<f32>();
        supported &= interior && energy > 0.0 && 2.0 * peak.1 >= 0.02 * part.len() as f32 * energy;
        if interior {
            let f = refine_bin(part, peak.0, peak.1, Phase::Quarter, &mut noop)?;
            tempi[q as usize] = (f64::from(BPM_PER_HOP) * f / (len * 4.0)) as f32;
        }
        std::eprintln!("part {q} {power} {}", tempi[q as usize]);
    }
    std::eprintln!("stable {}", supported && agreed_tempo(tempi).is_ok());
"""


def scan_code():
    head, tail = SCAN.rsplit('    std::eprintln!', 1)
    return head+POWER+'    std::eprintln!'+tail


def select(candidates):
    require(1 <= len(candidates) <= 3, 'candidate count')
    for c in candidates:
        require(len(c['power']) == 5 and all(math.isfinite(x) and x >= 0 for x in c['power']),
                'power geometry')
    winners = []
    for column in zip(*(c['power'] for c in candidates), strict=True):
        best = max(column)
        winners.append(column.index(best)+1 if best > 0 and column.count(best) == 1 else 0)
    rank = winners[0]
    change = (rank > 1 and len(set(winners)) == 1 and candidates[rank-1]['stable']
              and 40000 <= candidates[rank-1]['tempo'] <= 300000)
    return dict(winners=winners, shadow=rank if change else 0)


def parse_power(data, old):
    native, candidates = [], []
    for line in data.splitlines(keepends=True):
        fields = line.decode().split()
        if fields[0] == 'full':
            candidates.append(dict(lag=int(fields[1]), power=[float(fields[2])], tempi=[]))
        elif fields[0] == 'part':
            c = candidates[-1]
            require(int(fields[1]) == len(c['tempi']), 'quarter order')
            c['power'].append(float(fields[2]))
            c['tempi'].append(float(fields[3]))
        elif fields[0] == 'stable':
            require(fields[1] in ('true', 'false'), 'support')
            candidates[-1]['stable'] = fields[1] == 'true'
        else:
            native.append(line)
    record = parse(b''.join(native), old)
    for c, scan in zip(candidates, record['scans'], strict=True):
        require(c['lag'] == scan[0] and 'stable' in c, 'scan identity')
        c['tempo'] = scan[-1]
    result = select(candidates)
    result['change'] = 0 if delivery(old['raw']).beats else result['shadow']
    return dict(native=record, candidates=candidates, **result)


def baseline(base):
    return json.loads(bound(base/'s406-20261214/capture.json',
                      '7df79602dc6d15298f9e852b8cdc9f180ec9bdf84ff844ebfef9958ad5379bd6'))


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'), scan=scan_code())
    with tempfile.TemporaryDirectory() as work:
        result = capture(base, binary, Path(work), parser=parse_power)
    require([r['native'] for r in result] == baseline(base), 'S406 replay')
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
