# S371 local tempo audit, 2026-12-14

Host development at 7183c02. Keep S341 and all original scores. The
registered result is **uncertain**. A separate exploratory audio check
supports local tempo variation. Neither fixed grid is a reliable clock
for assessing the entire performance. No human annotation, candidate
change, training, holdout, hardware or release claim.

## What the offset measures

The unique [S370](S370-PHASE.md) remaining failure with unwrapped
displacement above one beat has 667 S341 intervals spanning 317643 ms.
The first 667 actual DAT intervals span 317117 ms, a difference of
526 ms. Using the nominal DAT period instead gives 527 ms rounded.
These are elapsed-time differences between two fixed clocks (125.99
and 126.20 BPM). Neither is a measured end-of-song error against audio.

## Frozen development check

Reuse all 26 paired S370 captures. Compare the two beat lists at 70 ms
using the S370 whole and quarter criteria. For each estimator integrate
successive gaps rounded to integer cycles using the median S341 period.
Fit one least-squares line and retain its residuals without phase resets.
Split by 32 S341 beats, skipping tails under 16. Require both event
counts at least 80% of expected, local pair F1 at least 0.80 and local
slope-derived BPM difference at most 0.50. Require the whole-song pair
pass and at least 80% supported blocks (minimum three). Both 90th
percentiles of absolute residuals at most 70 ms indicate compatibility
with constant tempo. Both above 70 ms and correlation of supported
block median residuals at least 0.80 indicate coherent nonlinear timing.
Keep other outcomes uncertain or unsupported.

| Group | Compatible | Nonlinear | Uncertain | Unsupported |
|---|---:|---:|---:|---:|
| Passing controls | 13 | 0 | 2 | 2 |
| Clock sensitive | 2 | 0 | 0 | 2 |
| Phase disputes | 2 | 0 | 0 | 2 |
| Drift | 0 | 0 | 1 | 0 |

On the drift recording, pair F1 was 0.966 (minimum quarter 0.919).
17/21 blocks qualified. The two event sequences implied 2 and 32
missing cycles respectively. Their global fit residuals reached 187
and 496 ms at the 90th percentile. Residual correlation was only
0.614. Cycle counting across gaps can change the fitted slope.
Broadband onset strength at beats relative to adjacent midpoints was
1.36 for S341 and 2.18 and 2.30 for the two estimators.

## Exploratory audio check after the uncertain result

On the same verified PCM use the S363 broadband flux at 100 Hz.
Within each original block maximize normalized correlation over eight
cycles, using linear interpolation, common overlap and a 0.01 BPM
step within ±5% of S341. The search uses neither estimator timestamps
nor DAT. Compare only the 17 previously supported blocks. The sample
is selected and the search depends on the S341 rate and boundaries.

The two local rate series correlate at 0.996. Their average ranges
from 124.44 to 128.11 BPM. The audio estimate ranges from 123.59 to
127.88 BPM and correlates with the average at 0.930.

| Comparator | Mean absolute difference from audio estimate (BPM) |
|---|---:|
| Local model average | 0.316 |
| Fixed S341 | 0.928 |
| Fixed DAT | 0.919 |

This supports testing local tracking. A global BPM correction would
leave substantial local differences. Next test an audio-only local
tracker on the development controls, with explicit gap handling,
bounded phase continuity and a veto on any regression to stable grids.
Keep the four unsupported blocks visible and test on separate material
before considering a Rust change.

## Replay

Use the S370 private WSL environment with one CPU worker, 3 GiB VM,
90 s decode timeout and fresh private outputs. No per-track files in Git.

```bash
timeout 1800 python "$tools/apta_s371_drift.py" "$base" scores.json
timeout 1800 python "$tools/apta_s371_pulse.py" "$base" scores.json pulse.json
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

The two stages took 6.04 and 5.91 s with peak RSS of 253312 and
249428 KiB. Both reproduced the saved rows exactly. All 76 tests passed.

| Private artifact | SHA-256 |
|---|---|
| protocol.md | 219fc6f210a5cb13e5c93f3195b2441eb9ce516d1e3b6d9488800583561e51d9 |
| followup.md | 241cefd0ecfcccb958b79e5f4269181f90e413100670a9bffba3bd66f47b045e |
| scores.json | 5249addabd1f7aaa8a9008aef41422e3417c64233bef4308512c015c3ee5e028 |
| pulse.json | 34e47fb13dae53d05666d72e3f3e690fcd9270005dacbd5e145c1090c4b4b1e1 |
