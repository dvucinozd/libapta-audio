# SPDX-License-Identifier: Apache-2.0
"""Separate edition screening from ungraded S341 replay on supplied MP3s."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import wave
from zipfile import ZipFile

from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery, flux
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s454_pulse import PEAKS
from apta_s458_inventory import SETS, PINS
from apta_s459_binding import ARCHIVE, REV, events, norm, thirds, timing


def prior(base):
    dirs = [base/f's{i}-20261214' for i in SETS]
    pin = ''.join(sha((d/f).read_bytes())+'\n' for d in dirs for f in ('bindings', 'capture.json'))
    require(sha(pin.encode()) == PINS, 'chart manifests')
    rows = json.loads(bound(base/'s453-20261220/a.json', PEAKS))
    rows += json.loads(bound(base/'s446-20261219/delivery.json',
                             'eb80a92a03ebcda62c24af8a877ad4c3c49f01fa527d8528e4b7d0843c622dfc'))['rows']
    for i, folder in zip(SETS, dirs, strict=True):
        records = read(folder/'capture.json')
        rows += records[1] if i == 390 else records
    require(len(rows) == 756+178+283, 'prior records')
    return {r['pcm'] for r in rows}


def decode(path):
    data = run(['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1', '-i', path,
                '-map', '0:a:0', '-ar', '48000', '-ac', '2', '-f', 's16le', '-']).stdout
    require(60*192000 <= len(data) <= 600*192000 and len(data) % 4 == 0, 'duration')
    return data


def check(z, path, pcm):
    rows = csv.DictReader(io.StringIO(z.read(f'harmonixset-{REV}/dataset/metadata.csv').decode()))
    row, = [r for r in rows if r['Time Signature'] == '3|4'
            and norm(path.stem).removesuffix('officialaudio') == norm(r['Title'])]
    times = events(z, row)
    require(times, 'reference support')
    n = float(row['Duration'])
    env = flux(pcm)[:, 0]
    return dict(delta=len(pcm)/192000-n, parts=list(thirds(env, times, n)),
                timing=timing(env, times, n))


def replay(base, pcm):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'input.wav'
        with wave.open(str(path), 'wb') as out:
            out.setparams((2, 2, 48000, 0, 'NONE', 'not compressed'))
            out.writeframes(pcm)
        return run([base/'s356-20261213/control', path]).stdout.decode()


def process(base, manifest, mode):
    verify(base)
    require(mode in ('check', 'replay'), 'stage')
    seen = prior(base)
    rows = []
    for line in manifest.decode().splitlines():
        digest, name = line.split('  ', 1)
        path = Path(name)
        bound(path, digest)
        pcm = decode(path)
        key = sha(pcm)
        require(key not in seen, 'duplicate PCM')
        seen.add(key)
        item = dict(source=digest, pcm=key, frames=len(pcm)//4)
        if mode == 'check':
            with ZipFile(io.BytesIO(bound(base/'s458-20261220/labels.zip', ARCHIVE))) as z:
                item.update(check(z, path, pcm))
        else:
            item['raw'] = replay(base, pcm)
        rows.append(item)
    require(len(rows) == 2, 'supply')
    return rows


def summary(checks, captures):
    counts = Counter()
    for c, p in zip(checks, captures, strict=True):
        require(all(c[k] == p[k] for k in ('pcm', 'source', 'frames')), 'binding')
        d = delivery(p['raw'])
        counts.update(files=1, duration_ok=int(abs(c['delta']) <= 5),
                      bpm=int(bool(d.bpm_x100)), grid=int(bool(d.beats)), meter=int(bool(d.meter)))
        counts[c['timing']] += 1
    return dict(counts=counts, graded=0, matched_controls=0)


if __name__ == '__main__':
    base, mode, digest, output = sys.argv[1:]
    manifest = bound(Path('sources.sha256'), digest)
    result = (summary(read(Path('check.json')), read(Path('replay.json'))) if mode == 'summary'
              else process(Path(base), manifest, mode))
    with Path(output).open('x') as out:
        json.dump(result, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
