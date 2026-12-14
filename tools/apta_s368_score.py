# SPDX-License-Identifier: Apache-2.0
"""Score frozen S368 changes and enforce the publication boundary."""
import argparse
from collections import Counter
import csv
from pathlib import Path

from apta_rekordbox_grid import read_reference, score
from apta_s341 import read, require, sha, verify
from apta_s341_audit import delivery
from apta_s368_bars import Delivery, eligible, inputs


def changed(before, after, frames):
    if before == after:
        return False
    require(eligible(before, frames) and after.meter == 0 and
            after.bpm_x100 == before.bpm_x100 and
            after.beats == tuple((t, 65535, bpm) for t, _, bpm in before.beats),
            'forbidden delivery change')
    return True


def evaluate(base, frozen, digest, labels):
    verify(base)
    require(sha(frozen.read_bytes()) == digest, 'changed delivery')
    require(sha(labels.read_bytes()) ==
            'e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8', 'DJ labels')
    with labels.open() as f:
        truth = {r['track']: r for r in csv.DictReader(f)}
    path = base/'s366-20261214/scores.json'
    require(sha(path.read_bytes()) ==
            '5e18b70e7454f6d276bb0d025ea19ffba7fd7753ba747a4d92f1171645660210', 'S366')
    models = {r['index']: r for r in read(path)}
    totals, removed = Counter(), Counter()
    for entry, r in zip(inputs(base), read(frozen), strict=True):
        kind, key, n, raw, _, row = entry
        require((kind, key) == (r['group'], r['key']), 'wrong recording')
        d = delivery(raw)
        out = Delivery(r['bpm'], r['meter'], tuple(map(tuple, r['beats'])))
        hide = changed(d, out, n)
        require(not hide or kind != 'short', 'short regression')
        categories = [kind]
        if d.meter and kind == 'full':
            data = (base/f's356-20261213/refs/{key}.dat').read_bytes()
            require(sha(data) == row['dat'], 'DAT identity')
            ref = read_reference(data, n, 48000)
            s = score(d, ref)
            categories.append('joint' if s['joint'] else 'failed_joint')
            if s['grid_ok']:
                m = models[key]
                group = 'dispute' if m['rb'] else 'control'
                categories.append(group + '_' + m['supports'])
            else:
                categories.append('failed_grid')
        if d.meter and kind == 'dj':
            t = truth[key]
            near = [p for ms, p, _ in d.beats if
                    abs(ms*48-int(t['downbeat_frame'])) <= float(t['beat_period_frames'])*.1]
            categories.append('aligned' if 0 in near else 'missed_anchor')
            if not near:
                categories.append('no_beat_near_anchor')
        if d.meter:
            categories.append(kind+'_meter')
        totals.update(categories)
        if hide:
            removed.update(categories)
    require([totals[k] for k in ('full', 'dj', 'short', 'joint', 'failed_joint', 'aligned',
                                 'missed_anchor', 'dispute_Rekordbox', 'dispute_neither')] ==
            [119, 59, 740, 8, 12, 3, 12, 6, 1], 'baseline')
    for k in sorted(totals):
        print(k, 'removed', removed[k], 'of', totals[k])
    return (removed['dispute_Rekordbox'] + removed['dispute_neither'] > 0
            and removed['failed_joint'] > 0 and removed['missed_anchor'] > 0
            and not any(removed[k] for k in
                        ('joint', 'control_both', 'dispute_S341', 'aligned', 'short')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('frozen', type=Path)
    parser.add_argument('digest')
    parser.add_argument('labels', type=Path)
    args = parser.parse_args()
    passed = evaluate(args.base, args.frozen, args.digest, args.labels)
    print('screen passed' if passed else 'reject activation')
    raise SystemExit(0 if passed else 1)
