# S428 archive-only doubled rival diagnostic

Parent bc4da34a4ac4f847671414ab94414d87b952f589. Use the exposed
S427 outputs at most 100 BPM with an S398 candidate within 1% of
twice the selected rate. Freeze evidence before replaying grades.
Expect ten chart half rates, five chart matches and six DAT matches.
No fresh audio, training, holdout, hardware or output changes.

For target twice the proposal record S398 rank and S380 fractions
of windows supporting it by path, strongest peak and any peak,
within 1% including silent windows in the denominator. Record first
native weighted scan rank reaching the target per S406 and first
actual hit within 1%. Keep actual doubled proposal and nearby local
candidate grades separate. Compare against S403 and S426.

Use S421 lags on DAT. External S427 preserved ordered scan widths
and rounded millibpm but discarded lag numbers. Enumerate lags
19–140 with identical S406 width and compatible rate, allowing
half-bin refinement and half a millibpm rounding. Zero rate gives
no rate constraint. Retain all possibilities. Mark first access
uncertain if compatible lags disagree on first reachable rank.
Cross-check known DAT lags. Never infer absence beyond rank three.

Report ranges by family and speed error, plus joint collisions of
local rank, native access rank and hit rank. A useful stronger
signal needs all half errors strictly above controls, or earlier
ranks with missing last. Missing access evidence is inconclusive.
On overlap close this direction without fitting or switching rates.
One worker, 3 GiB VM, 1800 s per stage. Preserve failures, stop on
integrity errors, retry repairs only. Keep records private.

Preflight at 25219bd stopped before grading on a missing synthetic
PCM identifier. Preserve the log and add the fixture field only.
Keep the frozen capture, comparison logic and population unchanged.

## Result — close doubled-rate selection

The S427 grades replayed exactly. Both literal doubling and switching
to the nearby local rival fixed all ten chart half rates and broke all
11 correct slow controls. The 21 examples were selected for having a
doubled rival. These are diagnostic counts, not a population error rate.

Each triple is the doubled candidate's S398 rank, first reachable
native scan rank and first actual native hit rank. Zero means absent
in the recorded scans, which cover at most three weighted lag peaks.

| Triple | Chart half | Chart correct | DAT correct |
|---|---:|---:|---:|
| 2, 0, 0 | 3 | 1 | 1 |
| 2, 3, 0 | 0 | 1 | 0 |
| 2, 3, 3 | 3 | 1 | 0 |
| 3, 0, 0 | 3 | 0 | 1 |
| 3, 3, 3 | 1 | 2 | 4 |

Seven errors share a triple with chart controls and seven with DAT
controls. These sets overlap. Every error shares a triple with at
least one correct control across the two families. Switching on a
third-scan hit alone would fix four and break seven. The chart scans
had unique compatible lags in 35/41 cases and two possible lags in
six. Every combination gave the same first access rank for each
song. All 18 DAT scans contained the known lag among possible lags.

Window support for twice the proposal, in percent (min / median / max):

| Evidence | Chart half | Chart correct | DAT correct |
|---|---|---|---|
| Smoothed path | 0 / 0 / 44.2 | 0 / 0 / 0 | 0 / 0 / 0 |
| Strongest peak | 3.4 / 17.5 / 40.8 | 5.8 / 14.4 / 22.4 | 0 / 2.9 / 19.0 |
| Any peak | 60.3 / 92.8 / 98.0 | 67.2 / 78.1 / 90.6 | 65.7 / 89.4 / 98.3 |

As in [S403](S403-DOUBLE.md), even frequent doubled peaks support
correct slow music. The native ranks add no reliable discriminator
to the overlap seen in [S426](S426-PAIRS.md). The comparisons test
individual ranges and joint ranks, not every possible classifier.
Keep S341 and all existing grades. Stop S427, no threshold fitting,
automatic octave changes or P4 work. Next prioritize qualification
of current outputs on representative full DJ songs. Separate tempo
coverage and precision from grid timing and bar alignment.

## Reproduction

Capture dbf3f390645dce0b1e6d2b5a00827f9296643218 and grading tree
5e7bc1f156f039fc2ff12b7d5afc5560a8483556. S427 WSL environment,
empty private directory. All 265 Python tests passed on rerun.
Capture 2.06 s at 53716 KiB peak RSS, first grade 14.08 s at
116048 KiB. Two scores were byte-identical.

```sh
timeout 1800 python "$tools/apta_s428_double.py" "$base" > hash
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
for out in score check; do
    timeout 1800 python "$tools/apta_s428_score.py" "$base" "$(cat hash)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 6abdac1395cbcf105416fae9341676d93e57fbd3c2a11bc40cceaeb58c34b045 |
| Score | d51e957c1f5a8f5833e6632dfd25c8ee54812da1d955767ffe723eaa254aab32 |
