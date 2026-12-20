# SPDX-License-Identifier: Apache-2.0
"""Private Harmonix candidate search and three-part timing preflight."""
from collections import Counter
import csv
import io
import json
from pathlib import Path, PureWindowsPath
import re
import sys
from zipfile import ZipFile

import numpy as np

from apta_s341 import require, sha
from apta_s341_audit import flux
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s458_labels import ARCHIVE, REV


def norm(s):
    return re.sub('[^a-z0-9]', '', s.casefold()).removeprefix('the')


def matches(row, item):
    a, t = norm(row['Artist']), norm(row['Title'])
    name = norm(PureWindowsPath(item['path']).stem)
    return bool(a and t and ((a, t) == (norm(item['artist']), norm(item['title']))
                             or (a in name and t in name)))


def controls(target, pool):
    def errors(row):
        return tuple(abs(float(row[k])/float(target[k])-1) for k in ('BPM', 'Duration'))
    return sorted([r for r in pool if norm(r['Artist']) != norm(target['Artist'])
                   and errors(r)[0] <= .1 and errors(r)[1] <= .2], key=errors)


def thirds(env, times, duration):
    x = np.pad(np.asarray(env, dtype=float), 500)
    for i in range(3):
        start, end = [round(duration*100*j/3) for j in (i, i+1)]
        y = np.zeros(end-start)
        ticks = np.rint(np.asarray(times)*100-2).astype(int)
        y[ticks[(ticks >= start) & (ticks < end)]-start] = 1
        if y.sum() < 16:
            yield None
            continue
        y -= y.mean()
        part = x[start:end+1000]
        if len(part) < len(y)+1000:
            part = np.pad(part, (0, len(y)+1000-len(part)))
        n = len(y)
        prefix = [np.r_[0., v.cumsum()] for v in (part, part*part)]
        sums, squares = [v[n:] - v[:-n] for v in prefix]
        scale = np.linalg.norm(y)*np.sqrt(np.maximum(0, squares-sums*sums/n))
        corr = np.correlate(part, y, 'valid')/np.maximum(scale, 1e-10)
        peak = int(corr.argmax())
        margin = corr[peak]-max(corr[abs(np.arange(len(corr))-peak) > 5])
        yield peak-500, float(corr[peak]), float(margin)


def timing(env, times, duration):
    offsets = []
    for part in thirds(env, times, duration):
        if part is None:
            return 'short'
        offset, peak, margin = part
        if peak < .10:
            return 'weak'
        if margin < .02:
            return 'ambiguous'
        offsets.append(offset)
    return 'consistent' if max(offsets)-min(offsets) <= 3 else 'inconsistent'


def events(z, row):
    m = int(row['Time Signature'][0])
    path = f"harmonixset-{REV}/dataset/beats_and_downbeats/{row['File']}.txt"
    data = [(float(t), int(p), int(b)) for line in z.read(path).splitlines()
            if line.strip() for t, p, b in [line.split()]]
    if len(data) < 16 or not all(t < u and 1 <= p <= m and q == p % m + 1 and d == b+int(q == 1)
                                for (t, p, b), (u, q, d) in zip(data, data[1:])):
        return []
    n = float(row['Duration'])
    return [t for t, _, _ in data] if 0 <= data[0][0] <= .1*n and .9*n <= data[-1][0] <= n else []


def preflight(z, items):
    rows = list(csv.DictReader(io.StringIO(z.read(f'harmonixset-{REV}/dataset/metadata.csv').decode())))
    require(len(rows) == 912, 'metadata')
    counts, checks, candidates, triples, seen = Counter(), Counter(), [], [], set()
    for r in rows:
        if r['Time Signature'] not in ('3|4', '4|4') or not 60 <= float(r['Duration']) <= 600:
            continue
        times = events(z, r)
        if not times:
            continue
        m = r['Time Signature'][0]
        counts['eligible_'+m] += 1
        if m == '3':
            triples.append(r)
        for item in items:
            if not matches(r, item) or abs(float(r['Duration'])-item['duration']) > 5:
                continue
            counts['candidate_'+m] += 1
            if m == '4':
                candidates.append(r)
            p = PureWindowsPath(item['path'])
            path = Path('/mnt')/p.drive[0].lower()/Path(*p.parts[1:])
            pcm = run(['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1', '-i', path,
                       '-map', '0:a:0', '-ar', '48000', '-ac', '2', '-f', 's16le', '-']).stdout
            require(60*192000 <= len(pcm) <= 600*192000, 'PCM length')
            seen.add(sha(pcm))
            checks[m+'_'+timing(flux(pcm)[:, 0], times, float(r['Duration']))] += 1
    require(counts['eligible_3'] == 2 and counts['eligible_4'] == 666, 'S458 parity')
    return dict(counts=counts, checks=checks, distinct_pcm=len(seen), files=len(items),
                comparable_controls=[len(controls(r, candidates)) for r in triples])


if __name__ == '__main__':
    with ZipFile(io.BytesIO(bound(Path(sys.argv[1]), ARCHIVE))) as archive:
        data = preflight(archive, json.loads(Path(sys.argv[2]).read_text()))
    print(json.dumps(data, sort_keys=True))
