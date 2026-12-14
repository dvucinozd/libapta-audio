# SPDX-License-Identifier: Apache-2.0
"""Trace native routes in a temporary Rust copy. Never supply reference labels."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s380_capture import estimate, stage_harness
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s398_capture import pack
from apta_s399_consensus import choose
from apta_s402_capture import decision
from apta_s404_quiet import HZ, attenuate, audio, original


# Line numbers refer only to the source hash enforced by stage_harness.
FAIL = {552: 'short', 571: 'silence', 607: 'weak_lag', 636: 'no_peak',
        653: 'range', 665: 'retry_range', 704: 'quarter_range',
        725: 'quarter_edge', 730: 'quarter_energy', 761: 'grid_count',
        971: 'quarter_spread'}


def build(base, work, *, transform=None):
    stage_harness(base, work)
    path = work/'local/src/spectral_grid.rs'
    code = path.read_text().splitlines(keepends=True)
    for line, reason in FAIL.items():
        require(code[line-1].strip() == 'return Err(Error::NotAvailable);', 'site')
        code[line-1] = f'            std::eprintln!("stop {reason}");\n'+code[line-1]
    src = ''.join(code).replace('use crate::{', 'extern crate std;\nuse crate::{', 1)
    for needle, event in [
        ('if self.best.1 < 0.14', '"lag {} {}", self.best.0, self.best.1'),
        ('let phase = match select_phase', '"frequency {harmonic} {tempo}"'),
        ('let grid = match phase', '"phase {harmonic} {}", phase.is_some()'),
        ('self.quarter_tempi[usize::from(quarter)] =', '"quarter {quarter} {tempo}"'),
        ('// Local periodicity supports', '"agreed {tempo}"'),
    ]:
        require(src.count(needle) == 1, 'trace site')
        src = src.replace(needle, 'std::eprintln!('+event+');\n        '+needle)
    path.write_text(transform(src) if transform is not None else src)
    subprocess.run(['cargo', 'build', '--locked', '--offline', '--release', '-j1'],
                   cwd=work, check=True, timeout=300)
    return work/'target/release/wav-audit'


def branch(lines, raw):
    d = delivery(raw)
    marker = lines[-1]
    if marker.startswith('stop '):
        require(not d.bpm_x100 and marker[5:] in FAIL.values(), 'stop')
        return marker
    require(d.bpm_x100, 'missing result')
    if marker.startswith('agreed '):
        require(sum(x.startswith('quarter ') for x in lines) == 4, 'quarters')
        key = 'quarters'
    else:
        key = {'phase false true': 'grid', 'phase false false': 'ambiguous',
               'phase true true': 'harmonic', 'phase true false': 'harmonic_ambiguous'}[marker]
    require(bool(d.beats) == (key == 'grid'), 'grid mismatch')
    return key


def votes(windows, rates):
    require(len(windows) >= 4, 'too few windows')
    if not rates:
        require(not choose(windows, rates), 'empty replay')
        return dict(blocks=[], failed=['no_candidates'], winner=0)
    blocks, failed, start = [], [], 0
    size, extra = divmod(len(windows), 4)
    for q in range(4):
        count = size + (q < extra)
        scores = []
        for v in rates:
            weights = [max([4-j for j in (1, 2, 3) if 100*abs(w[j]-v) <= v],
                           default=0) for w in windows[start:start+count]]
            scores.append([sum(weights), weights.count(3), v])
        scores.sort(reverse=True)
        score, first, winner = scores[0]
        rival = scores[1][0] if len(scores) > 1 else 0
        reasons = []
        if first*3 < count*2:
            reasons.append('first')
        if 2*score < 3*rival:
            reasons.append('margin')
        if q and winner != blocks[0]['winner']:
            reasons.append('switch')
        if reasons and not failed:
            failed = reasons
        blocks.append(dict(start=start, n=count, scores=scores, winner=winner,
                           rival=rival, reasons=reasons))
        start += count
    accepted = 0 if failed else winner
    require(accepted == choose(windows, rates), 'vote mismatch')
    return dict(blocks=blocks, failed=failed, winner=accepted)


def trace(base, binary, probe, wav, pcm, p, expected=None, *, changed=False):
    key, n = sha(pcm), len(pcm)//4
    require(changed or key == p['pcm'], 'original PCM')
    with wave.open(str(wav), 'wb') as f:
        f.setparams((2, 2, HZ, n, 'NONE', 'not compressed'))
        f.writeframes(pcm)
    control = run([base/'s356-20261213/control', wav]).stdout
    result = run([binary, wav])
    require(result.stdout == control and (changed or control == p['raw'].encode()),
            'S341 bytes')
    lines = result.stderr.decode().splitlines()
    raw = control.decode()
    row = dict(pcm=key, n=n, lines=lines, branch=branch(lines, raw), raw=raw)
    if expected is not None:
        proc = run([probe, wav])
        require(proc.stdout == control, 'S380 bytes')
        bins = np.frombuffer(proc.stderr, '<f4').reshape(-1, 2).astype(float)
        cur = pack(key, n, raw, estimate(bins, n))
        require(changed or all(cur[k] == p[k] for k in cur), 'S403 replay')
        require(expected['pcm'] == key and
                decision(cur) == (expected['state'], expected['rate']), 'S404 route')
        row.update(windows=cur['windows'], rates=cur['rates'],
                   vote=votes(cur['windows'], cur['rates']))
    return row


def capture(base, work, binary):
    verify(base)
    probe = base/'s380-20261214/probe/target/release/wav-audit'
    bound(probe, '0cf6de89ee5ea98f2fad2c708a503e33b7f7906b502ec344d16fb135d4ce9887')
    paired = json.loads(bound(base/'s404-20261214/capture.json',
                        '7528e632a61f2412a6adf2d3f9d9b3886de9f2acf75f56b12571011a2be6643c'))
    args = base, binary, probe, work/'input.wav'
    prior, pairs = [], []
    for p, pcm in audio(base, work, original(base), states=('prior', 'proposal')):
        if decision(p)[0] == 'prior':
            prior.append(trace(*args, pcm, p))
        else:
            before, after = paired[len(pairs)]
            quiet = attenuate(pcm, len(pcm)//(8*HZ)-2)
            pairs.append([trace(*args, pcm, p, before),
                          trace(*args, quiet, p, after, changed=True)])
        print(len(prior), len(pairs), flush=True)
    require((len(prior), len(pairs), len(paired)) == (94, 19, 19), 'coverage')
    return dict(prior=prior, pairs=pairs)


if __name__ == '__main__':
    base = Path(sys.argv[1])
    binary = build(base, Path('probe'))
    with tempfile.TemporaryDirectory() as work:
        records = capture(base, Path(work), binary)
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
