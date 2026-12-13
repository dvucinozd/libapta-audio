# SPDX-License-Identifier: Apache-2.0
"""Replay the private S341 development inputs using a locked host executable."""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import subprocess
import tempfile
import wave


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def local(name):
    p = PureWindowsPath(name)
    return Path('/mnt', p.drive[0].lower(), *p.parts[1:])


def verify(base):
    for line in Path(__file__).with_suffix('.sha256').read_text().splitlines():
        digest, name = line.split()
        require(sha((base / name).read_bytes()) == digest, 'changed ' + name)


def sample(src, dest, n, start=0):
    with wave.open(str(src)) as f:
        f.setpos(start)
        data = f.readframes(n)
        require(len(data) == n * f.getsampwidth() * f.getnchannels(), 'short read')
        with wave.open(str(dest), 'wb') as out:
            out.setparams(f.getparams())
            out.writeframes(data)
    return sha(data)


def decode(item, row, wav):
    source = local(item['path'])
    data = source.read_bytes()
    require(sha(data) == row['source'], 'source changed')
    copy = wav.with_name('source' + source.suffix)
    copy.write_bytes(data)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1',
                    '-y', '-i', str(copy), '-map', '0:a:0', '-ar', '48000', '-ac',
                    '2', '-c:a', 'pcm_s16le', '-map_metadata', '-1', str(wav)],
                   check=True, timeout=90)
    with wave.open(str(wav)) as f:
        require(f.getparams()[:4] == (2, 2, 48000, row['n']), 'geometry')
        pcm = f.readframes(row['n'])
    require(sha(pcm) == row['pcm'], 'PCM changed')
    return pcm


def songs(base):
    full = base / 's356-20261213'
    items = [i for i in read(full / 'pool.json') if 60 <= i['length'] <= 600]
    for i, (item, row) in enumerate(zip(items, read(full / 'frozen.json'), strict=True)):
        if row['valid']:
            yield i, item, row


def replay(base, outputs, tmp, binary):
    def run(wav, expected):
        actual = subprocess.run([str(binary), str(wav)], capture_output=True,
                                text=True, check=True, timeout=90).stdout
        require(actual == expected, 'delivery changed ' + wav.stem)
    wav = tmp / 'input.wav'
    short = base / 's350-20261213'
    gt = base / 'neural-reference-20261022'
    files = {r['track']: gt / 'prepared-availability/audio' / r['file']
             for r in read(gt / 'comparison-source-domain/inputs.private.json')['tracks']}
    for group, stage in [('new', 349), ('last', 348), ('prior', 347), ('old', None)]:
        rows = read(short / (group + '.json'))
        for r in rows:
            k = r['key']
            src = (base / f's{stage}-20261213/audio' / (k + '.wav') if stage else
                   files.get(k, base / 'ballroom-development-20261022/prepared/audio' / (k + '.wav')))
            require(sample(src, wav, r['frames']) == r['pcm'], 'clip PCM')
            run(wav, r['raw'])
        print(group, len(rows), flush=True)

    paired = base / 's352-20261213'
    sections = read(paired / 'sections.json')
    prefixes = read(paired / 'outputs.json')
    receipt = (outputs / 's341-wav-gap-20261213/candidate.txt').read_bytes()
    require(sha(receipt) == 'ce1146274244c2e4566c8af0d702db4e9cb54115ab930e1851b5539156915e78', 'receipt')
    files = [p for pattern in ('s302*/*export/*.wav', 's296*/*.wav', 's301*/*.wav',
                               's313*/*export/*.wav', 's317*/*export/*.wav')
             for p in sorted(outputs.glob(pattern))]
    count = 0
    full = ''
    for src, controls in zip(files, read(short / 'paired.json'), strict=True):
        digest = sha(src.read_bytes())
        for sec, control in zip([30, 90, 180, None], controls, strict=True):
            path = src
            if sec:
                path = tmp / 'prefix.wav'
                sample(src, path, sec * 48000)
            raw = subprocess.run([str(binary), str(path)], capture_output=True,
                                 text=True, check=True, timeout=90).stdout
            require(raw.splitlines()[-1] == control[0], 'bench result')
            if not sec:
                full += raw
            for r in prefixes:
                if r['sha'] == digest and r['sec'] == sec:
                    require(raw.replace('track=' + src.stem, 'track=full') == r['raw'], 'prefix')
                    count += 1
        for r in sections:
            if r['sha'] == digest:
                path = tmp / 'excerpt.wav'
                sample(src, path, r['n'], r['start'])
                run(path, r['raw'])
                count += 1
    require(count == 80 and full == receipt.decode(), 'bench coverage')
    print('bench 10 full + 30 prefix + 48 sections', flush=True)

    tracks = read(base / 'recorded-20261022/spent-development.private.json')['tracks']
    dj = read(base / 's360-20261213/dj.json')
    eligible = [r for r in tracks if 2880000 <= r['source_total_frames'] <= 28800000]
    for r, expected in zip(eligible, dj, strict=True):
        data = (outputs / 'apta-1.1-acceptance-review/audio' / r['file']).read_bytes()
        require(sha(data) == r['sha256'] and r['track'] == expected['key'], 'DJ input')
        wav.write_bytes(data)
        run(wav, expected['raw'])
    print('DJ', len(dj), flush=True)
    total = 0
    for _, item, row in songs(base):
        decode(item, row, wav)
        run(wav, row['raw'])
        total += 1
        if total % 20 == 0:
            print('full', total, flush=True)
    require(total == 119, 'full coverage')
    print('full', total, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('outputs', type=Path)
    parser.add_argument('--binary', type=Path)
    args = parser.parse_args()
    verify(args.base)
    with tempfile.TemporaryDirectory() as work:
        replay(args.base, args.outputs, Path(work),
               args.binary or args.base / 's356-20261213/control')
