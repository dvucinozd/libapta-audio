# SPDX-License-Identifier: Apache-2.0
"""Independent raw SoundStretch BPM estimates. No Mixxx postprocessing."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s386_score import reference
from apta_s387_capture import packages
from apta_s389_reference import agreement, selection, verify_pcm


def detect(binary, path):
    result = run([binary, path, '-bpm'])
    found = re.findall(rb'Detected BPM rate ([0-9.]+)', result.stdout+result.stderr)
    return round(float(found[0])*100) if len(found) == 1 else None


def audit(folder, binary):
    bound(binary, 'b42d2fe54b625460335830c826439cdbf494077aa000ef7d60b6ea6c76bec73e')
    cohort = selection(folder)
    estimates = {}
    for i, (name, record, _) in cohort.items():
        path = Path('import')/name
        verify_pcm(path, record)
        estimates[i] = detect(binary, path)
    rows = []
    for i, (_, z, names) in enumerate(packages(folder)):
        if i not in cohort:
            continue
        _, record, kind = cohort[i]
        _, points = reference(z.read(names[1]), names[0], record['n']/48)
        bpm = estimates[i]
        chart = 6000000/points[0][1]
        vote = agreement(bpm, chart, record['paired']) if bpm else 'unknown'
        rows.append(dict(kind=kind, vote=vote, estimate=bpm, chart=chart, proposal=record['paired']))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('binary', type=Path)
    args = parser.parse_args()
    rows = audit(args.folder, args.binary)
    print(Counter((r['kind'], r['vote']) for r in rows))
    with Path('secondary.json').open('x') as out:
        json.dump(rows, out, allow_nan=False)
