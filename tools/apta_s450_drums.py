# SPDX-License-Identifier: Apache-2.0
"""Supplementary GMD train inventory and private S450 waveform replay."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import zlib
from urllib.request import Request, urlopen
from zipfile import ZipFile

from apta_s341 import require, sha
from apta_s386_capture import bound
from apta_s450_capture import capture

GMD = 'https://storage.googleapis.com/magentadata/datasets/groove/groove-v1.0.0.zip'
ETAG = '"99db7e2a087761a913b2abfb19e86181"'
MIDI = '651cbc524ffb891be1a3e46d89dc82a1cecb09a57c748c7b45b844c4841dcc1e'
SWD = '85380a2186885c7baf5881e1391ef08e53070ec4615546f2e9278991fb26ce33'


class Remote(io.RawIOBase):
    """Read the ZIP central directory and selected members without storing 5 GB."""
    size = 5111599714
    pos = 0

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, n=-1):
        end = self.size if n < 0 else min(self.size, self.pos+n)
        if end <= self.pos:
            return b''
        require(0 <= self.pos and end-self.pos < 128*1024**2, 'range size')
        req = Request(GMD, headers={'Range': f'bytes={self.pos}-{end-1}', 'If-Match': ETAG})
        with urlopen(req, timeout=60) as response:
            require(response.status == 206 and response.headers['ETag'] == ETAG and
                    response.headers['Content-Range'] == f'bytes {self.pos}-{end-1}/{self.size}',
                    'range response')
            data = response.read()
        require(len(data) == end-self.pos, 'short range')
        self.pos = end
        return data


def select(rows):
    pool = [r for r in rows if r['split'] == 'train' and r['beat_type'] == 'beat'
            and 60 <= float(r['duration']) <= 600]
    triples = [r for r in pool if r['time_signature'] == '3-4']
    require(len(triples) == 4, 'triple inventory')
    selected = list(triples)
    for r in triples:
        candidates = [s for s in pool if s['time_signature'] == '4-4'
                      and s['drummer'] == r['drummer'] and s not in selected]
        selected.extend(sorted(candidates, key=lambda s: (
            abs(int(s['bpm'])-int(r['bpm'])), abs(float(s['duration'])-float(r['duration']))))[:3])
    require(len({s['id'] for s in selected}) == 16, 'paired controls')
    return selected


def inventory(z):
    return select(list(csv.DictReader(z.read('groove/info.csv').decode().splitlines())))


def fetch():
    with ZipFile(io.BytesIO(bound(Path('midi.zip'), MIDI))) as midi, ZipFile(Remote()) as z:
        rows = inventory(midi)
        require(z.read('groove/info.csv') == midi.read('groove/info.csv'), 'metadata')
        hashes = []
        for i, r in enumerate(rows):
            path = Path(f'input-{i}.wav')
            entry = 'groove/'+r['audio_filename']
            if not path.exists():
                data = z.read(entry)
                with path.open('xb') as f:
                    f.write(data)
            data = path.read_bytes()
            info = z.getinfo(entry)
            require(len(data) == info.file_size and zlib.crc32(data) == info.CRC, 'member')
            hashes.append(sha(data))
            print(len(hashes), flush=True)
        with Path('inputs.json').open('x') as out:
            json.dump(hashes, out)


if __name__ == '__main__':
    if sys.argv[1] == 'fetch':
        fetch()
    else:
        previous = json.loads(bound(Path('capture.json'), SWD))
        digests = json.loads(bound(Path('inputs.json'), sys.argv[2]))
        require(len(digests) == 16, 'inputs')
        files = ((str(i), bound(Path(f'input-{i}.wav'), digest)) for i, digest in enumerate(digests))
        with tempfile.TemporaryDirectory() as work:
            result = capture(Path(sys.argv[1]), files, Path(work), 16)
        require({r['pcm'] for r in previous}.isdisjoint(r['pcm'] for r in result), 'SWD overlap')
        with Path('drums.json').open('x') as out:
            json.dump(result, out, allow_nan=False)
