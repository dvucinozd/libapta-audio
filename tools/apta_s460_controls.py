# SPDX-License-Identifier: Apache-2.0
"""Select covered DJ controls separately without exporting reference clocks."""
import csv
import json
from itertools import islice
from pathlib import Path
import sys

from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s386_capture import bound
from apta_s429_score import assess
from apta_s446_score import references
from apta_s452_score import DJ


if __name__ == '__main__':
    base, labels = map(Path, sys.argv[1:])
    dj = json.loads(bound(base/'s446-20261219/capture.json', DJ))
    with labels.open() as f:
        lookup = {row['track']: row for row in csv.DictReader(f)}
    selected = []
    for group, row, ref, args in islice(references(base, lookup, dj), 59):
        require(group == 'dj', 'control set')
        if assess(delivery(row['raw']), ref, *args).get('passed') and row['pcm'] not in selected:
            selected.append(row['pcm'])
        if len(selected) == 2:
            break
    require(len(selected) == 2, 'passing controls')
    with Path('controls.json').open('x') as out:
        json.dump(selected, out)
    print(sha(Path('controls.json').read_bytes()))
