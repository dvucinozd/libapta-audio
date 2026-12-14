# SPDX-License-Identifier: Apache-2.0
"""Private S367 offline listening pack and strict human response scorer."""
import argparse
import base64
from collections import Counter
import io
import json
from pathlib import Path
import secrets
import shutil
import tempfile
import wave

from apta_s341 import decode, read, require, sha, verify
from apta_s341_audit import delivery
from apta_s366_capture import cohort


def excerpt(pcm, grid, quarter, jitter, origin):
    first = len(grid)*quarter//4 - 16 + jitter
    ticks = grid[first:first+32]
    require(len(ticks) == 32 and all(e[1] == (ticks[0][1]+k) % 4
                                    for k, e in enumerate(ticks)), 'bad beat sequence')
    start = (grid[first-1][0]+ticks[0][0])*24
    end = (ticks[-1][0]+grid[first+32][0])*24
    require(0 <= start < end <= len(pcm)//4, 'range')
    data = io.BytesIO()
    with wave.open(data, 'wb') as f:
        f.setparams((2, 2, 48000, 0, 'NONE', ''))
        f.writeframes(pcm[start*4:end*4])
    public = dict(origin=origin, times=[t*48-start for t, _, _ in ticks],
                  frames=end-start, audio=base64.b64encode(data.getvalue()).decode())
    return public, (ticks[0][1]-origin) % 4, start


def prepare(base, folder, key):
    verify(base)
    require(not key.exists() and not folder.exists(), 'destination exists')
    folder.mkdir()
    rng = secrets.SystemRandom()
    bundle = secrets.token_hex(16)
    order = [list(range(17)), list(range(17, 34))]
    for block in order:
        rng.shuffle(block)
    rows = [None]*34
    with tempfile.TemporaryDirectory() as work:
        for j, (i, item, row) in enumerate(cohort(base)):
            pcm = decode(item, row, Path(work)/'input.wav')
            grid = delivery(row['raw']).beats
            for block, q in enumerate((1, 3)):
                k = order[block][j]
                public, offset, start = excerpt(pcm, grid, q, rng.randrange(4), rng.randrange(4))
                path = folder / f'clip{k}.js'
                path.write_text('window.sampleData=' + json.dumps(public) + ';')
                rows[k] = dict(index=i, offset=offset, quarter=q, start=start,
                               pcm=row['pcm'], digest=sha(path.read_bytes()))
            print(j+1, flush=True)
    (folder/'session.js').write_text('window.bundle=' + json.dumps(bundle) + ';')
    with key.open('x') as out:
        json.dump(dict(bundle=bundle, rows=rows), out)
    shutil.copyfile(Path(__file__).with_suffix('.html'), folder/'index.html')


def combine(key, answers):
    require(key['bundle'] == answers['bundle'], 'wrong bundle')
    require(type(answers['votes']) is list and
            len(answers['votes']) == len(key['rows']) == 34, 'incomplete')
    pairs = {}
    for entry, vote in zip(key['rows'], answers['votes'], strict=True):
        require(type(vote) is int and 1 <= vote <= 6, 'invalid vote')
        q = entry['quarter']
        track = pairs.setdefault(entry['index'], {})
        require(q in (1, 3) and q not in track, 'duplicate')
        track[q] = (vote-1+entry['offset']) % 4 if vote <= 4 else None
    require(len(pairs) == 17 and all(len(p) == 2 for p in pairs.values()), 'coverage')
    return {i: p[1] if p[1] == p[3] else None for i, p in pairs.items()}


def score(base, key, answers, out):
    votes = combine(read(key), read(answers))
    path = base / 's366-20261214/scores.json'
    require(sha(path.read_bytes()) ==
            '5e18b70e7454f6d276bb0d025ea19ffba7fd7753ba747a4d92f1171645660210', 'S366')
    results = []
    for r in read(path):
        vote = votes[r['index']]
        verdict = ('open' if vote is None else 'both' if vote == r['rb'] == 0 else
                   'S341' if vote == 0 else 'Rekordbox' if vote == r['rb'] else 'neither')
        results.append(dict(index=r['index'], dispute=bool(r['rb']), listener=vote,
                            supports=verdict, models=r['supports']))
    with out.open('x') as f:
        json.dump(results, f, indent=2)
    print(Counter((r['dispute'], r['supports']) for r in results))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('key', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--answers', type=Path)
    args = parser.parse_args()
    if args.answers:
        score(args.base, args.key, args.answers, args.output)
    else:
        prepare(args.base, args.output, args.key)
