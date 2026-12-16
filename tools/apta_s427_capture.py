# SPDX-License-Identifier: Apache-2.0
"""Pair archived local clocks with native weighted lag searches, without labels."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha
from apta_s382_capture import run
from apta_s386_capture import bound, packages
from apta_s390_capture import packages as pairs, transfer
from apta_s402_capture import sources
from apta_s404_quiet import original
from apta_s406_capture import parse
from apta_s406_score import bounds
from apta_s424_capture import archived
from apta_s426_pairs import choices


def select(rates, scans):
    hits = [[r for r in rates if abs(v-10*r)*100 <= 10*r] for v in scans]
    winner = rates[0] if rates else 0
    second = len(hits) >= 2 and winner in hits[1]
    rival = any(r != winner for group in hits[:2] for r in group)
    return dict(value=winner if second and not rival else 0, hits=hits,
                third=any(r != winner for group in hits[2:] for r in group))


def external(base, groups, work, binary, controls):
    src, wav = work/'src.mp3', work/'input.wav'
    for i, name, reader in [(0, 's386', packages), (2, 's402', sources),
                            (3, 's387', pairs), (4, 's390', transfer)]:
        for p, (_, z, names) in zip(groups[i], reader(base/(name+'-20261214')), strict=True):
            old = controls[p['pcm']]
            if old['state'] != 'absent':
                continue
            src.write_bytes(z.read(names[0]))
            run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
                 '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
                 '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
            with wave.open(str(wav)) as f:
                n = f.getnframes()
                require(f.getparams()[:3] == (2, 2, 48000) and
                        sha(f.readframes(n)) == p['pcm'], 'PCM')
            result = run([binary, wav])
            require(result.stdout == old['raw'].encode(), 'native output')
            data = parse(result.stderr, old)
            yield p['pcm'], n, [(s[0], s[-1]) for s in data['scans']]


def capture(base, work):
    binary = base/'s406-20261214/probe/target/release/wav-audit'
    bound(binary, '0d5696374b6bb7699ece1b5812b02db12f30f9fb6e5b9c3396dfae390ee0392f')
    rows = choices(base)
    groups = original(base)
    controls = {r['pcm']: r for r in archived(base)}
    traces = json.loads(bound(base/'s421-20261215/capture.json',
                        '10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98'))
    scans = {}
    for p, t in zip(groups[1], traces, strict=True):
        require(p['pcm'] == t['pcm'] and controls[p['pcm']]['lines'][:2] == t['lines'][:2],
                'S421 replay')
        if controls[p['pcm']]['state'] == 'absent':
            scans[p['pcm']] = (t['n'], [(c['lag'], c['tempo']) for c in t['candidates']])
    require(len(scans) == 47, 'S356')
    for key, n, candidates in external(base, groups, work, binary, controls):
        require(key not in scans, 'duplicate')
        scans[key] = (n, candidates)
        print(len(scans)-47, flush=True)
    require(len(scans) == 194, 'external coverage')
    for row in rows:
        if row['state'] != 'absent':
            continue
        n, candidates = scans.pop(row['pcm'])
        values = [v for _, v in candidates]
        require(1 <= len(values) <= 3 and values[0] == row['first'], 'first rate')
        work_bins = []
        for lag, _ in candidates:
            low, high = bounds(n//512+1, lag)
            work_bins.append(max(0, high-low+1))
        row.update(scans=values, bins=work_bins, **select(row['rates'], values))
    require(not scans, 'pairing')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        rows = capture(Path(sys.argv[1]), Path(work))
    path = Path('capture.json')
    with path.open('x') as out:
        json.dump(rows, out, allow_nan=False)
    print(sha(path.read_bytes()))
