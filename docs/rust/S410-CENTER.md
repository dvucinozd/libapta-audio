# S410 lag centering and prior ablation

Parent beea152. Host-only diagnostic on exposed S409 and S406 archives.
Hypothesis: a positive mean raises the correlation floor and lets the
125 BPM prior dominate ranking. Compare uncentered and centered
correlation, each with and without the unchanged native prior. Subtract
the full-track f32 mean of the mixed third channel before both lag
products and energies, separately from the unchanged Hann scan input.
Do not center the channels feeding grid or phase. Use native accumulation
order and require exact native winner and scan replay.

Run the 103 S408 tracks and 94 S406 controls. Keep the 82 stable
abstentions primary, 16 unsupported and five delivered separate.
For each arm keep S406 positive local peak ordering and run its exact
frequency search on up to three peaks. Count first search access within
1% including interpolation, first refined matches, and top-three
refined matches. Record failure of the original 0.14 winner gate.
Scans below that gate are diagnostic only. Primary metric is a first
refined match at an admitted winner. The top-three ceiling never implies
a selection. Report matched gains and losses against the weighted
uncentered control, including regressions on correct deliveries.
Compare median lag score before weighting as a floor diagnostic.

Require improvement on the 82 without a single lost control hit to
consider a subsequent end-to-end trial. No changed lags enter publication.
Preserve S341 stdout exactly. No interpretation as delivered grid or
tempo accuracy. No training, threshold tuning, formal holdouts or P4.
Single worker, 3 GiB VM, 90 s children, 300 s build, 1800 s stage.
Freeze before scoring. Preserve failed artifacts, retry only integrity
repairs. Keep all individual evidence outside Git.

## Result at c8e8a6bff85372e2181d7d8c87f379f8002189cf

Reject all three global replacements. These counts measure first
refined frequencies within 1% at admitted winners, not new outputs.
All graded winners cleared 0.14. First-scan access counts equalled
first-match counts in every graded cohort.

| Arm | S409 stable first /82 | Top three /82 | S406 controls first /80 | Top three /80 | S406 disputed first /11 | S408 delivered first /5 |
|---|---:|---:|---:|---:|---:|---:|
| Native | 0 | 42 | 80 | 80 | 0 | 2 |
| No prior | 24 | 60 | 37 | 72 | 2 | 0 |
| Center and prior | 25 | 78 | 78 | 80 | 5 | 4 |
| Center only | 27 | 61 | 38 | 72 | 2 | 1 |

Centering lowered the median of per-track median unweighted
correlations from 0.7763 to 0.1383 on the stable abstentions and
from 0.6030 to 0.0353 on correct controls. The high uncentered floor
is consistent with mean energy masking rhythmic differences. Removing
the prior lost 43 control hits, and centering without it lost 42.

With centering and the original prior, 25 references appeared first,
34 second, 19 third and four outside the top three. The two lost first
hits were both grid controls, with both references now second. All
nine correct tempo-only controls stayed first. Both S405 corroborated
disagreements had a matching first estimate. On the five S408 deliveries
two matches were gained and neither previous match was lost. Three
S406 and 16 S408 unsupported inputs had no grades. No alternate lag
was fed into the phase, harmonic or quarter path. Do not equate 78/82
with usable tempos or generalize from the skewed S408 range.

Keep S341 and all existing deliveries. A distinct follow-up could test
one centered, prior-weighted fallback only after native abstention,
retaining phase and quarter safeguards and measuring actual new
tempo-only outputs. Reject incorrect or unsupported additions. Do
not use reference rank to pick a rate or pursue a global replacement.
Require separate transfer and target budget checks before deployment.

## Reproduction

S409 environment, empty private directory. After supplying the missing
48 kHz constant in the synthetic driver, silence and clicks preserved
S341 bytes. All four arms found 120 BPM on the click input. 199 tests
passed. All 197 unique PCM inputs matched native stdout and baseline
scan checks. An independent prior calculation matched both weighted
arms to 1e-5. Two grading passes were byte-identical. Build and capture
took 453.49 s at 299824 KiB peak RSS, scoring 5.31 s at 102796 KiB.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s410_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s410_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | ff4683a927021ea1ac61e709d0e74da7eaa39ca8a323cda3b0cacdd54c3b6cca |
| Scores | c396c270e0e880a2f0bf3c2c2f51d7edd30c454ca196ab42dc8e47f6639e00e2 |
