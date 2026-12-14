# S409 native abstention audit

Parent c9580a6. Host diagnosis on all 103 exposed S408 inputs. No
selection, relabeling, training, threshold change, firmware or deployment.
Determine where S341 loses phase support and where it finally stops.
Test whether the last gate alone accounts for missing usable tempos.

Replay the S405 executable on verified original PCM. Require identical
S408 raw stdout and all five original delivery traces. Count direct
lag/frequency stops, first phase rejection leading to harmonic retry,
second phase rejection leading to quarter checks, and mutually exclusive
terminal reasons. Keep ambiguous phase distinct from rejected phase.
Record the first failed quarter using the accepted prefix length.
A spread failure follows all four quarters.

For quarter entries replay the pinned S407 shadow probe to inspect
all four parts around the native fundamental even after the first
failure. Validate the first peak against S405. Count missing interior
peaks and low power (<0.02) on interior peaks. Report the first failing
quarter separately from all affected quarters. No inference about
unobserved quarters from early exit alone.

Freeze before reference access. Reproduce S408 scores. Separate 82
stable-map abstentions, 16 unsupported abstentions and five deliveries.
Compare fundamental and retry at S386 1% tolerance, including half and
double as errors. Report S406 first-scan access and shadow top-three
refined coverage among quarter entries to distinguish upstream errors
from lost reference-aligned rates. No reference-supported tempo
constitutes phase or grid acceptance. Stop on any integrity error,
preserve failures and retry after repair only. One worker, 3 GiB VM,
90 s children and 1800 s stage. Keep all individual data private.

## Result at 65cf0b44233ea1a19cc27eed46cbc73cc2c11181

Keep the quarter checks. All 82 stable-map abstentions had already
missed the chart tempo before the first phase decision. The reference
was outside the fundamental search even with interpolation and 1%
tolerance in every case. Neither the fundamental nor the harmonic
retry agreed with the map on any of the 82. The retry searches near
twice the frequency but divides back to the original tempo level.

| Route | Stable abstentions | Other abstentions | Deliveries |
|---|---:|---:|---:|
| Passed lag and initial frequency scan | 82 | 16 | 5 |
| Initial phase failed, entered harmonic retry | 82 | 16 | 2 |
| Retry phase failed, entered quarters | 82 | 16 | 0 |
| First quarter rejected at search boundary | 41 | 7 | 0 |
| First quarter rejected on energy | 41 | 9 | 0 |

The last two rows partition the terminal stops. No abstention reached
the second quarter in native execution. Independent S407 full-part
replay around the same fundamental found no passing quarter among
328 stable-map parts (108 boundary, 220 energy) or 64 unsupported
parts (17 boundary, 47 energy). A boundary failure includes a missing
interior peak. Unsupported inputs retain the 13 variable, two coverage
and one range exclusions. All five controls reproduced the S408
decisions and traces. Three grids passed the initial phase stage and
two tempo-only deliveries came via harmonic retry, one with ambiguity.

The reference was available after refinement at weighted rank two
on 22 tracks and rank three on 20. The other 40 had no hit in these
three scans. In a retrospective check, strongest full power agreed
with the chart in 41 of the 42 accessible cases, or 41/82 overall.
Do not promote this selector. S407 found regressions on correct controls.

The sample is skewed. Of the 82 stable abstentions, 74 charts are
162–188 BPM and eight are 82–94 BPM. Winning integer lags correspond
to 93.75–133.93 BPM and initial refined values to 93.056–133.532 BPM.
These observations cannot distinguish the influence of uncentered
correlation and the tempo prior. Do not extrapolate to general music.

Next compare raw, centered and prior-weighted lag rankings on the same
envelopes with S406 controls, keeping all downstream thresholds fixed.
Separate candidate availability from selection. Do not loosen phase or
quarter checks and do not infer musical timing from chart stability.

## Reproduction

Use the S408 environment and a private empty directory. 197 tests
passed. All 103 PCM identities and native outputs matched. Capture
took 180.07 s at 124740 KiB peak RSS, scoring 3.03 s at 49936 KiB.
Two scores matched byte for byte. A separate continuous-band check
confirmed the access misses and the recorded power and interior-peak
tests confirmed all 328 stable-map part failures. No hardware run.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s409_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s409_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 4c18d7bf8521f3d71ab1722fb481dc0b512108fab672ac0815e10e4f9aaed57c |
| Scores | e3e2a8c60a8915beae011fe90dc5dd1cc4229f70515e1451a84f4c9e0cda5384 |
