# SPDX-License-Identifier: Apache-2.0
"""Replay native S408 decisions without reading timing maps."""
import json
from pathlib import Path
import sys
import tempfile
import wave

from apta_s341 import require, sha, verify
from apta_s382_capture import run
from apta_s386_capture import bound
from apta_s405_trace import branch
from apta_s407_capture import parse_power
from apta_s408_capture import packages


def previous(base):
    return json.loads(bound(base/'s408-20261214/capture.json',
                      'f7c74e0b7e5a1cc2e8ae195ca4f44679884b4fd8fbadf6b0ed4714e9f1c252ca'))


def path_info(lines, raw):
    terminal = branch(lines, raw)
    freq = [line.split() for line in lines if line.startswith('frequency ')]
    require([x[1] for x in freq] == ['false', 'true'][:len(freq)], 'frequency order')
    quarters = [line.split() for line in lines if line.startswith('quarter ')]
    count = len(quarters)
    require(count <= 4 and [int(x[1]) for x in quarters] == list(range(count)), 'prefix')
    fallback = terminal.startswith('stop quarter_') or terminal == 'quarters'
    if fallback:
        require(len(freq) == 2 and
                (count == 4) == (terminal in ('quarters', 'stop quarter_spread')), 'fallback')
    else:
        require(not count, 'unexpected quarters')
    retry = len(freq) == 2 or terminal == 'stop retry_range' or (
        len(freq) == 1 and terminal in ('stop no_peak', 'stop range'))
    return dict(terminal=terminal, retry=retry, fallback=fallback,
                frequency=[int(x[2]) for x in freq], accepted=count,
                failed=count+1 if fallback and count < 4 else None)


def parts(candidate):
    reasons = []
    for tempo, power in zip(candidate['tempi'], candidate['power'][1:], strict=True):
        reasons.append('edge' if not tempo else 'energy' if power < .02 else 'ok')
    require(len(reasons) == 4, 'quarter count')
    return reasons


def capture(base, work):
    verify(base)
    trace, probe = [base/f's{i}-20261214/probe/target/release/wav-audit' for i in (405, 407)]
    bound(trace, '50a80ab131a1ee21b58fff0e50a04fcb4ff60e584b962c06c950ee081212ba50')
    bound(probe, '2e0e58767171e187f618cef9ce8a71adee2557bafb98627e40e9d38a304c2453')
    src, wav = work/'src.mp3', work/'input.wav'
    rows = []
    for p, (digest, z, names) in zip(previous(base), packages(base), strict=True):
        require(digest == p['source'], 'source')
        src.write_bytes(z.read(names[0]))
        run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-threads', '1', '-y',
             '-i', src, '-map', '0:a:0', '-ar', '48000', '-ac', '2',
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', wav])
        with wave.open(str(wav)) as f:
            require(f.getparams()[:4] == (2, 2, 48000, p['n']) and
                    sha(f.readframes(p['n'])) == p['pcm'], 'PCM')
        result = run([trace, wav])
        lines = result.stderr.decode().splitlines()
        require(result.stdout == p['raw'].encode() and lines == p.get('lines', lines), 'replay')
        row = dict(pcm=p['pcm'], lines=lines, **path_info(lines, p['raw']))
        if row['fallback']:
            other = run([probe, wav])
            require(other.stdout == result.stdout, 'probe')
            candidates = parse_power(other.stderr, dict(p, lines=lines))['candidates']
            reasons = parts(candidates[0])
            require(reasons[:row['accepted']] == ['ok']*row['accepted'], 'prefix replay')
            if row['failed'] and row['terminal'] != 'stop quarter_range':
                require(row['terminal'] == 'stop quarter_'+reasons[row['failed']-1], 'stop')
            row.update(parts=reasons, candidates=candidates)
        rows.append(row)
        print(len(rows), flush=True)
    require(len(rows) == 103, 'coverage')
    return rows


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        result = capture(Path(sys.argv[1]), Path(work))
    out = Path(sys.argv[2])
    with out.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(sha(out.read_bytes()))
