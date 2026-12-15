# SPDX-License-Identifier: Apache-2.0
"""Score frozen paired windows with exact S413 replay."""
from collections import Counter
import json
from pathlib import Path
import sys

from apta_s341 import require
from apta_s386_capture import bound
from apta_s412_score import score
from apta_s413_intervals import capture as intervals, MANIFEST
from apta_s413_score import summarize
from apta_s414_phase import capture


def match(w):
    if w['state'] != 'continuous':
        return w['state']
    if 'unsupported' in (w['left'], w['right']):
        return 'unpaired'
    sides = [s for s in ('left', 'right') if w[s] == 'same aligned']
    return '+'.join(sides) or 'neither'


def evaluate(base, rows):
    require(rows == capture(), 'phase replay')
    folder = base/'s413-20261215'
    old = json.loads(bound(folder/'capture.json',
                     'eefcb039e3373cff75e081fab5f23a5cb9fcfb0e798bb49b24156b8b06bac27c'))
    require(intervals(base) == old, 'S413 replay')
    prior = json.loads(bound(Path('score.json'),
                       '82e1b282eb25cc902c9362703a5e1e84325883554922d829bb7d65dc1e2a9124'))
    require(score(base, MANIFEST) == prior, 'S412 replay')
    require(summarize(old, prior) == json.loads(bound(folder/'score.json',
            '457ff487c077759e1165aac86c1dbd005924b1e17d5ecd1a9372096f22768831')), 'S413 grades')
    result = {}
    for row, before, p in zip(rows, old, prior, strict=True):
        require(row['pcm'] == before['pcm'], 'order')
        for kind in ('switch', 'control'):
            windows = [w for w in row['spans'] if w['kind'] == kind]
            if kind == 'switch':
                require(bool(windows) == before['streams'][0]['switch'], 'switch parity')
            for key in (kind, kind+' '+p['group']):
                c = result.setdefault(key, Counter())
                c['tracks'] += bool(windows)
                c['windows'] += len(windows)
                c['all_continuous'] += bool(windows) and all(
                    w['state'] == 'continuous' for w in windows)
                c['any_continuous'] += any(w['state'] == 'continuous' for w in windows)
                for w in windows:
                    c[w['state']] += 1
                    if w['state'] == 'continuous':
                        c['match '+match(w)] += 1
                        c[w['left']+' / '+w['right']] += 1
    return result


if __name__ == '__main__':
    data = json.loads(bound(Path(sys.argv[2]), sys.argv[3]))
    results = evaluate(Path(sys.argv[1]), data)
    with Path(sys.argv[4]).open('x') as out:
        json.dump(results, out, sort_keys=True, indent=2)
