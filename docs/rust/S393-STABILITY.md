# S393 APTA speed stability audit

Parent bdd86da. Host replay only, all 20 S392 renders, four known
recordings at five speeds. Do the frozen S387 and S390 proposals change
level with speed as Rekordbox sometimes does? Preserve S341 control
bytes and all prior grades. No learning, parameter changes, new audio,
device run or qualification. Original selection favored half-rate cases.

Capture using WAVs only, a constant temporary path for S341 and PCM for
S387/S390. Freeze output before opening the S392 manifest and scores.
Require every geometry and PCM hash and exact S387 diagnostic replay.
Use S392 actual scaled centi-BPM and 1% tolerance at full and half.
Report control, proposals alone and bypass (keep S341 whenever present).
Separate missing, neither, octave changes and coverage changes. Compare
179 vs 181 within each recording and all five speeds for consistency.
Stable level requires five observed estimates of the same supported
level. A missing estimate is not an octave flip. Report Rekordbox level
agreement among supported pairs only. No detector selection from this
audit. One worker, 3 GiB VM, 90 s child and 1800 s stage limits.
Stop on integrity failure, repair and repeat without overwriting runs.

## Result at 9864251bcfb75014f5496d68ebd86e9d19cd3cd6

S341 abstained on all 20, so bypass and standalone diagnostics agree.
Counts below are full / half / missing against the scaled chart.

| Target BPM | S387 | S390 | Rekordbox |
|---|---|---|---|
| 176 | 0 / 4 / 0 | 0 / 4 / 0 | 2 / 2 / 0 |
| 179 | 0 / 2 / 2 | 0 / 0 / 4 | 3 / 1 / 0 |
| 180 | 0 / 2 / 2 | 0 / 0 / 4 | 1 / 3 / 0 |
| 181 | 0 / 4 / 0 | 0 / 4 / 0 | 0 / 4 / 0 |
| 186 | 3 / 0 / 1 | 3 / 0 / 1 | 0 / 4 / 0 |

Across 179 to 181 S387 kept two half rates and gained two. S390
gained four half rates. Neither showed the three full-to-half changes
seen in Rekordbox. Across 181 to 186 both switched three recordings
from half to full and lost one estimate. Neither had any recording
stable across all five speeds. Rekordbox had one stable half rate.
Agreement with Rekordbox was 9/15 supported S387 pairs and 6/11 S390
pairs. No comparable S341 outputs. Keep both diagnostics rejected.

## Exploratory mechanism check after scoring

Of 16 S387 quarter contrasts per speed, 14 favored slow at 181 and
12 favored fast at 186 using the original ±0.02 threshold. A synthetic
check reproduced this sign change with no alternating accents. Feed
one column of evenly spaced Gaussian pulses directly to S387 evidence.
For 10 ms sigma, all 16 offsets favored slow at 176 and 181 and fast
at 186. At 179 and 180 all were weak. With 20 ms sigma all were weak
at every speed. These are cue measurements, not full PCM decisions.
The 100 Hz grid and linear interpolation of correlations at fractional
lags are plausible contributors. Causality on music remains open.

```python
import numpy as np
from apta_s387_capture import evidence
for bpm in (176, 179, 180, 181, 186):
    p = 120 / bpm
    for width in (.01, .02):
        for j in range(16):
            d = (np.arange(0, 40, .01) + j*.01/16 + p/2) % p - p/2
            print(bpm, width, j, evidence(np.exp(-.5*(d/width)**2)[:, None]))
```

## Reproduction

Use the S392 environment, private empty directory and original S392
output as src. All 157 tests passed. Capture 32.74 s (206896 KiB peak
RSS), scoring 1.39 s (39872 KiB). Repeat capture 34.77 s (207240 KiB).
Both captures and both score files were byte-identical across repeats.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s393_capture.py" "$base" "$src/import" capture.json > pin
timeout 1800 python "$tools/apta_s393_score.py" "$src" capture.json "$(cat pin)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 3346149d563abc61a2803730faeae2feb8476460c8c11fb82f2c85be19c3e7bd |
| Scores | 5e168bb6dd0b3b7abbe967a018be1649bdaa9fee41fb647d59be9c1969f9f619 |
