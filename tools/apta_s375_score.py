# SPDX-License-Identifier: Apache-2.0
"""Paired development scoring for S375. No reference enters the tracker."""
import argparse
from collections import Counter
import json
from pathlib import Path

from apta_rekordbox_grid import read_reference
from apta_s341 import local, require, sha, songs, verify
from apta_s341_audit import delivery
from apta_s373_capture import archive, control_rows, DIGEST
from apta_s373_score import live_truth, midi_truth
from apta_s374_score import assess
from apta_s374_tempo import inventory, HASHES


def references(base, name):
    if name == 'full':
        for _, item, r in songs(base):
            data = local(item['dat']).read_bytes()
            require(sha(data) == r['dat'], 'reference changed')
            ref = read_reference(data, r['n'], 48000)
            require(ref.supported, 'DAT support')
            yield r, ref.beats
        return
    if name == 'live':
        source = archive(base/'s373-20261214/labels.zip', 'f78aff60aa413cb4960c0c77cc31c243')
        original = [None]*34
    else:
        source = archive(base/'s369-20261214'/(name+'.zip'), DIGEST[name])
        original = control_rows(base, name)
    rows = [r for r in inventory(base, name) if 60*48000 <= r['n'] <= 600*48000]
    with source as z:
        for r, old in zip(rows, original, strict=True):
            if old is not None:
                require(r['pcm'] == old['pcm'], 'control mismatch')
            yield r, live_truth(z, r['path']) if old is None else midi_truth(z, name, r, old)


def scaled(paths, factor, truth, duration):
    if factor is None or truth is None:
        return None
    require(factor in (.5, 1., 2.), 'invalid scale')
    windows = [dict(peaks=[], path=None if p is None else factor*p) for p in paths]
    return assess(windows, truth, duration, None)['path']


def evaluate(base, capture, digest):
    verify(base)
    data = capture.read_bytes()
    require(sha(data) == digest, 'capture mismatch')
    groups = json.loads(data)
    scores = []
    for name in (*HASHES, 'full'):
        for (r, truth), p in zip(references(base, name), groups[name], strict=True):
            require(r['pcm'] == p['pcm'], 'pair mismatch')
            if delivery(r['raw']).bpm_x100:
                require(p == dict(raw=r['raw'], pcm=r['pcm']), 'changed S341')
                scores.append(dict(name=name, preserved=True))
                continue
            row = dict(name=name, preserved=False, known=truth is not None,
                       reason=p['reason'], factor=p['factor'], prior=p['prior'])
            for key, factor in [('baseline', 1.), ('prior_only', p['prior']), ('candidate', p['factor'])]:
                row[key] = scaled(p['paths'], factor, truth, r['n']/48)
            scores.append(row)
    require(len(scores) == 191 and sum(not r['preserved'] and r['name'] == 'full'
                                      for r in scores) == 58, 'coverage')
    return scores


def passes(row, key):
    return row[key] is not None and row[key]['passed']


def octave_error(result):
    counts = result['counts']
    return counts.get('half', 0)+counts.get('double', 0) > sum(counts.values())/2


def gate(rows):
    active = [r for r in rows if not r['preserved']]
    emitted = [r for r in active if r['factor'] is not None]
    live = sum(r['name'] == 'live' and passes(r, 'candidate') for r in active)
    lost = sum(passes(r, 'baseline') and not passes(r, 'candidate') for r in active)
    unknown = sum(not r['known'] for r in emitted)
    wrong = sum(r['known'] and not passes(r, 'candidate') for r in emitted)
    fixed = sum(r['name'] in DIGEST and passes(r, 'candidate') and
                octave_error(r['baseline']) for r in emitted)
    return dict(live=live, lost=lost, unsupported=unknown, failed=wrong, octave_fixes=fixed,
                passed=live >= 24 and not (lost or unknown or wrong) and fixed >= 1)


def report(rows):
    for name in (*HASHES, 'full'):
        group = [r for r in rows if r['name'] == name]
        active = [r for r in group if not r['preserved']]
        print(name, 'preserved', len(group)-len(active), 'absent', len(active),
              'known', sum(r['known'] for r in active), Counter(r['reason'] for r in active))
        for key in ('baseline', 'prior_only', 'candidate'):
            scored = [r[key] for r in active if r[key] is not None]
            print(key, len(scored), sum(s['passed'] for s in scored),
                  sum((Counter(s['counts']) for s in scored), Counter()))
    print(gate(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    scores = evaluate(args.base, args.capture, args.digest)
    with args.output.open('x') as out:
        json.dump(scores, out, allow_nan=False)
    report(scores)
