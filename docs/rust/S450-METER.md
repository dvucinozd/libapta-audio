# S450 · Meter and first-beat evidence, 2026-12-20

[SWD plan](S450-PLAN.md) · [SWD results](S450-RESULTS.json) ·
[GMD supplement](S450B-PLAN.md) · [GMD results](S450B-RESULTS.json)

**Retain beat-only delivery.** Separating the numerator from the first
beat is necessary but does not yet justify publishing either. Lack of
a grid precedes the meter decision in many recordings. No training,
new estimator, release, firmware change or COM3 run.

## Acoustic performances

[Schubert Winterreise v2.1](https://zenodo.org/records/10839767), Weiß et al.,
CC BY 3.0. Matched the two provided recordings per work to MusicXML and
performance annotations. Captured 46 of 48 complete WAVs at 60–600 s.
18 of those have constant explicit 3/4 or 4/4. The two performances
of each of nine works are related. 14 are in 3/4 and four in 4/4.
These are expressive voice and piano performances, outside the primary
DJ domain. The archive provides timed measure starts. It does not give
a human tap for every interior beat.

All 1070 integer bar starts were in range and consecutively numbered.
The first validation incorrectly required fractional end markers to be
in range too. Four exceeded the file end by 2.67–4.47 ms. Fixed the
check to apply to scored starts, counting late terminal markers separately.
No start shifted or dropped. Fractional pickups and ends are never scored.

| Meter | Recordings | Integer starts | S369 alignment supported | Final BPM | Grid | Raw meter |
|---|---:|---:|---:|---:|---:|---:|
| 3/4 | 14 | 790 | 2 | 0 | 0 | 0 |
| 4/4 | 4 | 280 | 1 | 0 | 0 | 0 |

Alignment uses annotated note attacks and positive log RMS increments.
Only three cleared the conservative correlation and lag checks. Failing
that proxy does not prove a broken annotation. No meter was emitted on
any of the 18. Accuracy among emitted meters is undefined. Retain the
result even though the following control is more regular.

## Supplemental drummer controls

[Groove MIDI Dataset](https://magenta.withgoogle.com/datasets/groove),
Gillick et al., Google LLC, CC BY 4.0. Human performances rendered to audio.
All four qualifying triple-meter train beats and 12 paired controls come
from two drummers. This uses a metronome clock from MIDI tick zero and
is sensitive to pickups and audio tails. No bar labels were shifted.
One 4/4 performance missed the alignment test. All 16 are retained in
the inventory, 15 contribute to timing comparisons.

| Supported only | Count | BPM match | Grid pass | Meter correct / wrong / missing | Downbeat F1 pass | Joint |
|---|---:|---:|---:|---:|---:|---:|
| 3/4 | 4 | 2 | 1 | 1 / 0 / 3 | 0 | 0 |
| 4/4 | 11 | 8 | 4 | 5 / 1 / 5 | 1 | 1 |

A grid pass requires tempo within 1% and 70 ms beat F1 at least .80
overall and .70 per quarter. The separate downbeat test requires .80
whole-track bar F1. The sole pass also cleared .70 in every quarter.
Joint requires the original grid, correct meter and downbeats together.
Of the five passing grids, four had a raw numerator and all four matched.
Only one also placed beat one correctly. Of seven raw meters on aligned
performances, six matched, including two on failing grids. This small
sample is unsuitable for calibrating a publication threshold.

Across all 16 drum controls the raw path gave 15 BPMs, nine grids and
seven meters. Beat-only retained all 3599 beats and zero native meters.
All captures matched S341 stdout, with identical BPM, beat times,
per-beat tempo and 466-column wave fingerprints across both modes.

## Historical development replay

S446 aggregate reproduced byte for byte, preserving 69339 beats,
11 joint passes and 18 ordinal disputes on passing grids with meter.
S350 locked short-clip grades remain separate. Among 50 triple-meter
clips only four had grids. Four emitted meters, two numerators matched
and one had a joint pass. Of 665 quadruple-meter clips, 334 had grids,
194 emitted meters, 183 numerators matched and 46 had joint passes.
25 clips had unknown reference meter. No threshold was tuned.

Decoded hashes were distinct within and between the new captures and
did not match S350, S446 or the checked S385 MusicNet selections.
This cannot exclude other excerpts, arrangements or performers. These
are development controls. Preserve original test and validation splits.

## Replay

Baseline 50c3d5c, SWD capture 539e09e, GMD registration e7eb515 and
combined capture 387d36a. Use S446 WSL venv, absolute tools, base and
labels paths. In a private directory obtain swd.zip via the v2.1 link
and midi.zip via the official MIDI-only v1.0.0 link. The fetching tool
requests only selected WAV members and verifies ETag, metadata and CRC.
Full GMD audio archive SHA was not checked. Freeze each capture before
scoring. Keep archives, member lists, tracks and event times local.

~~~bash
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$tools"
ulimit -v 3145728
timeout 1800 python "$tools/apta_s450_capture.py" "$base"
mkdir audit
(
  cd audit
  ln -s ../capture.json swd.json
  ln -s ../swd.zip .
  ln -s "$base/s446-20261219/capture.json" .
  timeout 1800 python "$tools/apta_s450_score.py" "$base" "$labels" \
    85380a2186885c7baf5881e1391ef08e53070ec4615546f2e9278991fb26ce33 report.json
  cmp report.json "$tools/../docs/rust/S450-RESULTS.json"
)
timeout 1800 python "$tools/apta_s450_drums.py" fetch
timeout 1800 python "$tools/apta_s450_drums.py" "$base" \
  49d811f414cb2121f4f03fbf538f8c91953932a382240c2509c029e8b94983b3
timeout 1800 python "$tools/apta_s450_drum_score.py" \
  7b720343649918a65166cce4b96ae4ced11aec86f487b4c8e4469e94d346f448 gscore.json
cmp gscore.json "$tools/../docs/rust/S450B-RESULTS.json"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
~~~

SWD capture 51.19 s, peak 374688 KiB. GMD capture 37.24 s, peak
472272 KiB. SWD scores 5.64 and 7.88 s, peak 113332 KiB. GMD scores
2.20 and 1.26 s, peak 66500 KiB. Both report pairs were byte-identical.
The refactored SWD capture reproduced the original byte for byte
(61.74 s, peak 392644 KiB). 297 Python tests passed.

## Next step S451

Host only. Locate where S341 loses the grid on the four aligned 3/4
drum performances and 50 exposed triple-meter clips. Partition no tempo,
wrong tempo level, phase abstention and actual meter errors. Preserve
4/4 controls and S446 grades. Do not retry S431 voting or reopen S449.
If the loss is upstream, defer any meter publication rule until there
is a usable grid and wider independent evidence.
