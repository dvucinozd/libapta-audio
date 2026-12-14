# S388 alternating low and high attacks

Host development diagnostic at 4d92f7d on the exposed [S387 pairs](S387-OCTAVES.md).
**Reject the veto.** It withheld neither octave error. All 13 correct
matched additions survived because no proposal was vetoed. Keep S341.
No fresh transfer, port, firmware, training or release change.

## Rule frozen before measurement

Use the S387 package and capture hashes, re-decode all 32 MP3s and require
identical PCM. Bypass S341 publications and missing S387 proposals. Only
PCM and the proposed BPM enter the rule. No pair, chart or track identity
enters the calculation. Save decisions before replaying the old grades.
Never substitute a rate or fill a gap.

Use positive changes of S375 log band amplitudes at 10 ms resolution.
Compare the lowest band (25 to below 100 Hz) with the mean of three
bands spanning 1 to below 8 kHz. These are proxies for attacks, with
no instrument separation. In each quarter take complete 12 s windows
every 3 s. Clip each stream at five times its window RMS. For each of
the two candidate rates compute the complex moment of each stream at
half the beat frequency, normalized by total attack strength. Alternating
attacks should have opposite phase. Score the negative real part of the
low moment times the conjugate of the high moment divided by the larger
magnitude. A window votes at 0.08 or above with a lead of at least 0.05.
A quarter requires a strict majority of all windows. Suppress only if
at least three quarters favor the opposite level.

Require both errors withheld, every correct addition preserved (including
the excluded pair control), unchanged S341 output and unchanged gaps.

## Evidence

| Matched additions | Tracks | Windows | Votes for either rate | Vetoed |
|---|---:|---:|---:|---:|
| Correct | 13 | 676 | 2 | 0 |
| Half rate | 1 | 80 | 0 | 0 |
| Double rate | 1 | 56 | 2 | 0 |

No matched quarter favored the opposite rate. The seven S341 deliveries,
six matched gaps and four excluded rows also remained unchanged.

Post-score audit compared the score at the chart level minus the other
score without modifying decisions. The median difference was positive
on only six of 13 correct additions and on the double-rate error. On
the half-rate error only 32 of 80 windows favored the reference, with
a nonpositive median difference. Overlapping windows are descriptive,
not independent trials. Lowering the threshold has no clear support.

Stop work on this veto. Before another detector change, compare independent
DJ tempo estimates on identical audio with the chart level on all 15
matched proposals, retaining any disagreements as explicit uncertainty.
Preserve the original grades. Do not select a reference to rescue S387.

## Reproduction

Use the S387 private folder and environment in an empty private directory.
One worker, 3 GiB VM, 90 s child and 1800 s stage limits.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s388_capture.py" "$s387" capture.json > log
timeout 1800 python "$tools/apta_s388_score.py" "$s387" capture.json "$(tail -1 log)" scores.json
python "$tools/apta_s388_audit.py" capture.json scores.json
```

146 tests passed. Repeated capture and scoring were byte-identical.
Capture 53.03 s (229252 KiB peak RSS), grading 1.42 s (52448 KiB).
These are host measurements only.

| Private artifact | SHA-256 |
|---|---|
| Protocol | 6eb1e7bbd3f740c0edd8bee10e29f8e4fd75e5fe426a3bcb60afef8ba6287d7d |
| Capture | c7a3399fef193d9c16032f71de5dda5360caabb74b697df8bbdd8bd438244a16 |
| Scores | c6d7c646ae5b5a98be2b406f17b5a7a9357688622604dd7ca0f4535bcf44496c |
