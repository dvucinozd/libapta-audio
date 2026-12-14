# S374 local tempo acquisition, 2026-12-14

Host development at 866ae8e. Use the same verified PCM as [S373](S373-TRANSFER.md).
All material was previously examined. No training, reserved holdouts,
new labels or hardware run. S341 deliveries are preserved. This test
does not generate beats, phase, meter or a replacement product BPM.

## Decision

Reject S374 as a replacement. It passed the live recovery requirement
and lost zero raw track passes, but retained only five of nine required
stable controls. Existing S341 outputs remain untouched.

| Group | Tracks | Fixed S341 | Independent windows | Tracked | Any of three peaks |
|---|---:|---:|---:|---:|---:|
| Live | 34 | 2 | 32 | 32 | 32 |
| Live without S341 output | 30 | 0 | 28 | 28 | 28 |
| Supported MIDI controls | 19 | 11 | 5 | 8 | 10 |
| Required stable controls | 9 | 9 | 3 | 5 | 5 |

The second and fourth rows are subsets. The comparison tests local
tempo only. A passing track does not imply a correct beatgrid.

| Tracked windows | Correct | Missing | Half | Double | Other | Scorable |
|---|---:|---:|---:|---:|---:|---:|
| Live | 2547 | 30 | 0 | 0 | 11 | 2588 |
| Live without S341 output | 2288 | 27 | 0 | 0 | 10 | 2325 |
| Supported MIDI controls | 992 | 110 | 139 | 78 | 30 | 1349 |
| Required stable controls | 653 | 48 | 0 | 0 | 22 | 723 |

Of 5300 windows, 1359 were on unsupported MIDI clocks and four live
windows lacked enough labels. On the 139 live change windows, tracking
raised correct estimates from 104 to 114, with 16 missing and nine
other errors. The longest live failure run was four consecutive windows.
Both failed live recordings exceeded 80% overall but missed a quarter.

Among four failing protected controls, two had only missing estimates.
The other two had both gaps and wrong rates. No protected control had
tracked octave errors. Across all 53 supported songs, five fixed-rate
passes were lost and 32 previous failures passed.

Restricting use to S341 abstentions alone would still leave a risk.
Only one of four MIDI abstentions passed. One remained at half tempo
for all 58 windows, another at double tempo for 78 with five missing.
Smoothness can preserve a wrong tempo level. Next test separate
evidence for the tempo level on abstentions, preserve all S341 outputs
and retain unknowns when evidence is insufficient. Verify on separate
material before using local tempo to track phase.

## Frozen protocol

Use every complete 12 s window starting at 3 s intervals, including
silence. The estimator receives only PCM-derived broadband and bass
spectral flux at 100 Hz and the source frame count. Standardize each
channel within each window, clip to ±3 and remove its remaining mean.
Compute autocorrelation divided by overlap length with channel weights
0.7 and 0.3. Interpolate at one through four cycles with weights 0.40,
0.25, 0.10 and 0.25 for each rate from 40 to 300 BPM in 0.25 steps.
Abstain when maximum evidence is below 0.10. Otherwise add a Gaussian
preference of height 0.12 around 120 BPM with natural log width 0.45.

Compare the highest scoring peak with the offline Viterbi path. Penalize
transitions by 0.12 times the squared log rate ratio divided by 0.03
squared. Allow ratios up to 1.10 in either direction and restart after
a missing observation. The path uses future observations. A diagnostic
also tests whether any of the top three peaks separated by at least 5%
matches the reference. This uses labels to select among candidates and
cannot serve as a detector. The fixed comparison repeats the original
S341 final rate wherever available.

Freeze all predictions before loading the S373 reference clocks.
Fit milliseconds against sequential beat index independently in each
half-open window with at least six events spanning at least 8 s.
Exclude missing references. Count missing predictions as failures.
A local rate within 2% passes. Classify half and double with the same
relative tolerance. A recording requires 80% correct overall and 70%
in each time quarter by window center with no empty quarter. The change
subset requires at least 1% reference movement from the immediately
preceding valid adjacent window. Overlapping windows are dependent.

The development gate requires at least 24 of 30 prior live abstentions
to pass, no lost independent-window track pass and all nine previously
passing stable MIDI controls to pass local tempo. All 34 eligible live
recordings have expert labels. Only 19 of the 38 MIDI controls have
supported clocks. The original long exclusion and 19 unsupported
reference cases stay outside the accuracy denominators.

## Reproduction

Use the S373 private WSL environment, frozen archives and captures.
Use a fresh private destination outside Git. One CPU worker per stage,
3 GiB VM, 90 seconds per decode, 1800 seconds per stage. No individual
scores or recordings are distributed.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s374_tempo.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s374_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

All 89 tests passed. Capture took 166.48 s with peak RSS 285300 KiB.
Scoring took 5.52 s with peak RSS 92800 KiB. Repeating scoring from
the frozen predictions reproduced all rows exactly.

| Binding | SHA-256 |
|---|---|
| Private protocol | 5e3d521873215cb23b8626f2ebd6c39f6118db3e4edbf72eabf373e9431e4c37 |
| Estimator | eb2ed18ffe30b1956657ba53db1fe5e56464578e4ac612d1be851172e6322bfc |
| Private capture | 9f7cb3dbd6db8a24d37bd7aa340317f976e845e77469cde8a34ed741b249e010 |
| Private scores | 019e54512cf59545489a595f3e35f6851a742e77e96c26602b8077a4b72a158a |
