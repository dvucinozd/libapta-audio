# SPDX-License-Identifier: Apache-2.0
"""Metadata-only feasibility screen. No audio or model scoring."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from apta_s341 import require
from apta_s386_capture import bound

REV = '64abeb509429e73d74559fb98e621dac866efea1'
ARCHIVE = '80125bc3d747d2bf594c137c3c4cf084ec4be8093f765c44a5e8b73de4a3af71'


def screen(z, shortlist=None):
    root = f'harmonixset-{REV}/dataset/'
    rows = list(csv.DictReader(io.StringIO(z.read(root+'metadata.csv').decode())))
    require(len(rows) == len({r['File'] for r in rows}) == 912, 'metadata')
    result = {}
    for m in (3, 4):
        counts = Counter()
        artists = set()
        for row in rows:
            if row['Time Signature'] != f'{m}|4':
                continue
            counts['tagged'] += 1
            n = float(row['Duration'])
            if not 60 <= n <= 600:
                continue
            counts['duration'] += 1
            data = z.read(root+'beats_and_downbeats/'+row['File']+'.txt')
            events = [(float(t), int(pos), int(bar)) for line in data.splitlines()
                      if line.strip() for t, pos, bar in [line.split()]]
            if len(events) < 16:
                continue
            if not all(t < u and 1 <= p <= m and q == p % m + 1 and d == b + int(q == 1)
                       for (t, p, b), (u, q, d) in zip(events, events[1:])):
                continue
            counts['cyclic'] += 1
            if 0 <= events[0][0] <= .1*n and .9*n <= events[-1][0] <= n:
                counts['span'] += 1
                if m == 3 and shortlist is not None:
                    shortlist.writerow({k: row[k] for k in shortlist.fieldnames})
                artists.add(row['Artist'].strip().casefold())
        result[str(m)] = dict(counts, distinct_artist_tags=len(artists))
    return result


if __name__ == '__main__':
    with ZipFile(io.BytesIO(bound(Path(sys.argv[1]), ARCHIVE))) as archive:
        with Path(sys.argv[2]).open('x', encoding='utf-8-sig', newline='') as out:
            writer = csv.DictWriter(out, ['Artist', 'Title', 'Release', 'Duration', 'MusicBrainz Id'])
            writer.writeheader()
            print(json.dumps(screen(archive, writer), sort_keys=True))
