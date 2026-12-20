# SPDX-License-Identifier: Apache-2.0
"""Inventory previously exposed charts, then replay a matched proxy subset."""
from collections import Counter
import io
import json
from pathlib import Path
import sys
import tempfile
import wave
from zipfile import ZipFile

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound

SETS = (386, 387, 390, 402, 408)
PINS = '702898182669a09ba188d10c23985444b9eec6d4f8b67108468313a01f9c971b'


def chart(text):
    tags = {}
    points = []
    section = ''
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('//'):
            continue
        if line.startswith('['):
            section = line
        elif section == '[TimingPoints]':
            parts = line.split(',')
            if int(parts[6]) == 1:
                points.append((float(parts[0]), float(parts[1]), int(parts[2])))
        elif section in ('[General]', '[Metadata]') and ':' in line:
            key, value = line.split(':', 1)
            tags[key.strip()] = value.strip()
    require(points and all(p > 0 for _, p, _ in points), 'timing')
    return tags['Artist'].casefold(), tags['AudioFilename'], points


def live(base):
    folder = base/'s373-20261214'
    rows = json.loads(bound(folder/'live-frozen.json',
                            '35c5e0bbb405a5813360b1c7768c3eaad92a88120b6c947a94c5d7cddd8b6716'))
    data = bound(folder/'labels.zip', '2f074b9b8e574578050a07cc78b65e8e17e857e6b10444ee44e1a46fdd8a4c1e')
    counts = Counter()
    with ZipFile(io.BytesIO(data)) as z:
        for r in rows:
            key = 'candombe_annotations/without_bar_number/'+Path(r['path']).stem+'.beats'
            positions = [int(x.split()[1]) for x in z.read(key).splitlines() if x.strip()]
            m = max(positions)
            cyclic = all(b == a % m + 1 for a, b in zip(positions, positions[1:]))
            counts[str(m) if cyclic else 'irregular'] += 1
    return counts


def inventory(base):
    dirs = [base/f's{i}-20261214' for i in SETS]
    pin = ''.join(sha((d/f).read_bytes())+'\n' for d in dirs for f in ('bindings', 'capture.json'))
    require(sha(pin.encode()) == PINS, 'package and capture manifests')
    songs = json.loads(bound(base/'s446-20261219/delivery.json',
                             'eb80a92a03ebcda62c24af8a877ad4c3c49f01fa527d8528e4b7d0843c622dfc'))
    prior = {r['pcm'] for r in songs['rows']}
    counts = Counter()
    artists, hashes, candidates = [], [], []
    for stage, d in zip(SETS, dirs, strict=True):
        records = json.loads((d/'capture.json').read_bytes())
        by_digest = {r['source']: r for r in (records[1] if stage == 390 else records)}
        for i, digest in enumerate((d/'bindings').read_text().splitlines()):
            path = d/f'{i}.osz'
            with ZipFile(io.BytesIO(bound(path, digest))) as z:
                name, = [f for f in z.namelist() if f.lower().endswith('.osu')]
                artist, audio, pts = chart(z.read(name).decode('utf-8-sig'))
                require(audio in z.namelist() and artist, 'audio or artist')
            artists.append(artist)
            meters = {p[2] for p in pts}
            m = pts[0][2] if len(meters) == 1 else None
            counts[str(m) if m in (3, 4) else 'mixed_or_other'] += 1
            r = by_digest.get(digest)
            if not r:
                continue
            hashes.append(r['pcm'])
            anchor, period, _ = pts[0]
            if (m in (3, 4) and len(pts) == 1 and audio.lower().endswith('.mp3')
                    and 60*48000 <= r['n'] <= 600*48000 and 0 <= anchor <= .2*r['n']/48
                    and 40 <= 60000/period <= 300):
                candidates.append(dict(r, stage=stage, path=path, digest=digest, audio=audio, artist=artist,
                                       bpm=60000/period, m=m))
    require(len(artists) == 285 and len(hashes) == 283, 'inventory')
    pcm = Counter(hashes)
    pool = [r for r in candidates if pcm[r['pcm']] == 1 and r['pcm'] not in prior]
    info = dict(charts=counts, distinct_artist_tags=len(set(artists)), pcm=len(hashes),
                distinct_pcm=len(pcm), overlap_s446=len(set(pcm) & prior),
                eligible=Counter(str(r['m']) for r in pool), live_positions=live(base))
    return pool, info


def match(pool):
    triples = [r for r in pool if r['m'] == 3]
    artists = {r['artist'] for r in triples}
    require(len(artists) == len(triples), 'triple artist overlap')
    controls = []
    for t in triples:
        options = [c for c in pool if c['m'] == 4 and c['stage'] == t['stage']
                   and c['artist'] not in artists and abs(c['bpm']-t['bpm']) <= .05*t['bpm']]
        if options:
            best = min(options, key=lambda c: (abs(c['bpm']-t['bpm']), abs(c['n']-t['n'])))
            controls.append(best)
            artists.add(best['artist'])
    return triples + controls


def replay(base, r, work):
    src, wav = work/'src.mp3', work/'input.wav'
    with ZipFile(io.BytesIO(bound(r['path'], r['digest']))) as z:
        src.write_bytes(z.read(r['audio']))
    run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
         '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
         '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
    with wave.open(str(wav)) as f:
        require(f.getparams()[:4] == (2, 2, 48000, r['n']) and
                sha(f.readframes(r['n'])) == r['pcm'], 'PCM')
    raw = run([base/'s356-20261213/control', wav]).stdout.decode()
    if 'raw' in r:
        require(raw == r['raw'], 'parity')
    d = delivery(raw)
    ratio = d.bpm_x100/100/r['bpm']
    level = next((name for k, name in [(1, 'match'), (.5, 'half'), (2, 'double')]
                  if abs(ratio/k-1) <= .01), 'other' if ratio else 'missing')
    return Counter({level: 1}, count=1, grid=int(bool(d.beats)), meter=int(bool(d.meter)),
                   agrees=int(d.meter == r['m']), parity=int('raw' in r))


if __name__ == '__main__':
    base = Path(sys.argv[1])
    verify(base)
    pool, report = inventory(base)
    selected = match(pool)
    results = {str(m): Counter() for m in (3, 4)}
    with tempfile.TemporaryDirectory() as work:
        for r in selected:
            results[str(r['m'])].update(replay(base, r, Path(work)))
    with Path(sys.argv[2]).open('x') as out:
        json.dump(dict(report, proxy=results), out, sort_keys=True, indent=2)
        out.write('\n')
