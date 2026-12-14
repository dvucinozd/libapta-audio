# SPDX-License-Identifier: Apache-2.0
"""Capture native decisions and full-power competitors without timing maps."""
import io
import json
from pathlib import Path
import sys
import tempfile
from urllib.parse import quote
import wave
from zipfile import ZipFile

from apta_s341 import require, sha, verify
from apta_s341_audit import delivery
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s404_quiet import original
from apta_s407_capture import parse_power


def packages(base):
    folder = base/'s408-20261214'
    catalog = json.loads(bound(base/'s402-20261214/catalog',
                         '19ce69861c3b4b7408495b20e29a166f5210674153c3a8dc1b4629e74b574234'))
    require(len(catalog) == len({r['artist_id'] for r in catalog}) ==
            len({r['artist']['name'].casefold() for r in catalog}) == 183, 'artist overlap')
    urls = bound(folder/'urls', 'bc15e0a1d728d7bc8d90a74a25b0a501bc45799b868f6c338192989788b7ae50')
    require(urls.decode().splitlines() ==
            [quote(r['osz'], safe=':/%?=&') for r in catalog[80:]], 'selection')
    pins = bound(folder/'bindings', 'ac8f75596d0ffcfbfee4e2a79c0302cdae37cf0ed6836c2994c5e0c531c396d0').decode().splitlines()
    require(len(pins) == len(set(pins)) == 103, 'binding count')
    for i, digest in enumerate(pins):
        with ZipFile(io.BytesIO(bound(folder/f'{i}.osz', digest))) as z:
            names = sorted((n for n in z.namelist()
                            if n.lower().endswith(('.mp3', '.ogg', '.osu'))),
                           key=lambda n: Path(n).suffix.lower())
            require(len(names) == 2 and names[1].lower().endswith('.osu'), 'members')
            yield digest, z, names


def ratio(native, alternative):
    require(native > 0 and alternative > 0, 'tempo')
    for num, den in ((3, 2), (2, 1)):
        target = 10*native*num
        if abs(alternative*den-target)*100 <= target:
            return f'{num}/{den}'
    return 'other'


def decide(raw, candidates):
    d = delivery(raw)
    powers = [c['power'][0] for c in candidates]
    best = max(powers)
    rank = powers.index(best)+1 if best > 0 and powers.count(best) == 1 else 0
    alt = candidates[rank-1]['tempo'] if rank > 1 else 0
    return dict(kind='grid' if d.beats else 'tempo', native=d.bpm_x100, alt=alt,
                ratio=ratio(d.bpm_x100, alt) if rank > 1 else ('first' if rank else 'tie'))


def capture(base, work):
    verify(base)
    seen = {p['pcm'] for group in original(base) for p in group}
    probes = [base/f's{i}-20261214/probe/target/release/wav-audit' for i in (405, 407)]
    bound(probes[0], '50a80ab131a1ee21b58fff0e50a04fcb4ff60e584b962c06c950ee081212ba50')
    bound(probes[1], '2e0e58767171e187f618cef9ce8a71adee2557bafb98627e40e9d38a304c2453')
    src, wav = work/'src.mp3', work/'input.wav'
    rows = []
    for digest, z, names in packages(base):
        p = dict(source=digest, kind='format')
        rows.append(p)
        if not names[0].lower().endswith('.mp3'):
            continue
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            n = f.getnframes()
            require(f.getparams()[:3] == (2, 2, 48000) and 60*48000 <= n <= 600*48000,
                    'geometry')
            key = sha(f.readframes(n))
        require(key not in seen, 'PCM overlap')
        seen.add(key)
        raw = run([base/'s356-20261213/control', wav]).stdout
        p.update(pcm=key, n=n, raw=raw.decode(), kind='absent')
        if delivery(p['raw']).bpm_x100:
            trace, power = [run([binary, wav]) for binary in probes]
            require(trace.stdout == power.stdout == raw, 'control mismatch')
            p['lines'] = trace.stderr.decode().splitlines()
            result = parse_power(power.stderr, p)
            p['candidates'] = result['candidates']
            p.update(decide(p['raw'], p['candidates']))
        print(len(rows), flush=True)
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        records = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(records, stream, allow_nan=False)
    print(sha(out.read_bytes()))
