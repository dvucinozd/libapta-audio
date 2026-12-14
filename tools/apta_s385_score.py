# SPDX-License-Identifier: Apache-2.0
"""Score frozen decisions using only observed, indexed MusicNet quarter notes."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
from statistics import median

import numpy as np

from apta_s341 import read, require, sha
from apta_s341_audit import delivery
from apta_s374_score import label, metrics
from apta_s385_capture import selection


def rate(idx, ms):
    return float(60000 / np.polyfit(idx, ms, 1)[0])


def reference(data, duration):
    by_index = defaultdict(list)
    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
        beat = float(row['start_beat'])
        if abs(beat-round(beat)) <= 1e-6:
            by_index[round(beat)].append(int(row['start_time'])*1000/44100)
    if len(by_index) < 16:
        return 'few', None
    idx = np.array(sorted(by_index))
    times = np.array([median(by_index[i]) for i in idx])
    if times[0] < 0 or times[-1] >= duration or np.any(np.diff(times) <= 0):
        return 'order', None
    if times[-1]-times[0] < .8*duration:
        return 'span', None
    windows = []
    total = int((duration-12000)//3000)+1
    for i in range(total):
        start = i*3000
        mask = (times >= start) & (times < start+12000)
        t = times[mask]
        if len(t) >= 6 and t[-1]-t[0] >= 8000:
            windows.append((int(4*(start+6000)/duration), rate(idx[mask], t)))
    if 10*len(windows) < 7*total or len({q for q, _ in windows}) < 4:
        return 'windows', None
    return 'supported', (rate(idx, times), windows)


def grade(bpm, ref):
    if not bpm:
        return 'absent'
    if ref is None:
        return 'unknown'
    clock, windows = ref
    value = bpm/100
    for kind, factor in [('half', .5), ('double', 2)]:
        if abs(value-factor*clock) <= .01*factor*clock:
            return kind
    if abs(value-clock) > .01*clock:
        return 'other'
    local = [(q, label(value, tempo)) for q, tempo in windows]
    return 'correct' if metrics(local)['passed'] else 'local'


def evaluate(folder, data, digest):
    require(sha(data) == digest, 'capture')
    files = {f['path']: f for f in read(folder/'tree')}
    rows = []
    for item, p in zip(selection(folder), json.loads(data), strict=True):
        require(p['source'] == item['lfs']['oid'], 'audio pair')
        key = item['path'][:-3]+'csv'
        raw = (folder/Path(key).name).read_bytes()
        blob = b'blob '+str(len(raw)).encode()+bytes([0])+raw
        require(hashlib.sha1(blob).hexdigest() == files[key]['oid'], 'annotation')
        if p['reason'] == 'duration':
            continue
        status, ref = reference(raw, p['n']/48)
        before = delivery(p['raw']).bpm_x100 if p['reason'] == 'bypass' else 0
        require(bool(before) == (p['reason'] == 'bypass') and
                bool(p.get('bpm')) == (p['reason'] == 'accepted'), 'publication')
        rows.append(dict(reason=p['reason'], status=status, before=grade(before, ref),
                         median=grade(before or p['median'], ref), after=grade(before or p['bpm'], ref)))
    return rows


def gate(rows):
    new = [r for r in rows if r['reason'] == 'accepted']
    return bool(new) and all(r['after'] == 'correct' for r in new) and all(
        r['after'] == r['before'] for r in rows if r['reason'] == 'bypass')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('capture', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = evaluate(args.folder, args.capture.read_bytes(), args.digest)
    with args.output.open('x') as out:
        json.dump(records, out, allow_nan=False)
    print(Counter(r['status'] for r in records), Counter(r['reason'] for r in records))
    for group in (records, [r for r in records if r['reason'] != 'bypass']):
        for key in ('before', 'median', 'after'):
            print(key, Counter(r[key] for r in group))
    print('transfer pass', gate(records))
