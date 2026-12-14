# S394 fractional-lag isolation

Parent a751fa0. Diagnostic host-only test on exposed development data.
Hypothesis: linear interpolation biases the contrast when different
multiples of the same pulse have different fractional frame positions.
Replace only interpolation of the normalized 100 Hz autocorrelation
by normalized Lanczos sinc with radius 16 (32 taps). Use integer lags
up through 616 to cover the 600-frame endpoint. Keep S387 and S390
search, normalization, thresholds, bypass and grading unchanged.

First repeat the S393 equal Gaussian pulses (160 trials, five targets,
two widths, 16 subframe offsets, 40 s). Require reduced false votes
at absolute contrast >=0.02 and no slow-to-fast reversal at 181/186.
Check integer identity, DC, known fractional sinusoid and alternating
accents. Report residual votes. Then replay all 20 S392 variants and
the 32+26 S390 tracks for diagnosis even if synthetic improvement is
incomplete. Require identical S393 and S390 control captures and scores.
Freeze all decisions from PCM before opening the reference manifests
and timing labels. Require fewer flips with no coverage loss on speeds,
no lost correct additions relative to each corresponding baseline,
no wrong or unsupported additions and the S390 gate in both cohorts.
Keep S341 byte-identical. Count abstentions separately. Reject on any
failure without tuning. Stop on integrity failure, preserve partial
outputs and repair only the fault. One worker, 3 GiB VM, 90 s child,
1800 s stage. No training, hardware or fresh acceptance claim.

## Result — synthetic improvement, musical rejection

The linear sampler produced 48/160 false votes on equal pulses. All
16 narrow offsets favored slow at 176 and 181 and fast at 186. Lanczos
produced zero threshold crossings. Maximum absolute contrast fell from
0.05652 to 0.00813. Both recovered the expected slow rate on all trials.

| S392 speed sweep | Full | Half | Missing | Recordings with flips |
|---|---:|---:|---:|---:|
| S387 linear | 3 | 12 | 5 | 3 |
| S387 Lanczos | 0 | 11 | 9 | 0 |
| S390 linear | 3 | 8 | 9 | 3 |
| S390 Lanczos | 0 | 6 | 14 | 0 |

Both lost all three full estimates at 186. Only one recording had
complete stable estimates with revised S387 (all half), none with
revised S390. S341 abstained on all 20. Exploratory attribution found
the same median slow rate in both samplers on every render, equal to
half the nominal speed. At 186 the 16 quarter contrasts changed from
12 fast / 3 slow / 1 weak to 5 fast / 7 slow / 4 weak. Interpolation
affects the octave vote but fixing this bias alone fails the music test.

| Matched missing cases | Correct | Half | Double | Absent |
|---|---:|---:|---:|---:|
| Development, either linear | 13 | 1 | 1 | 6 |
| Development, either Lanczos | 12 | 2 | 1 | 6 |
| Transfer S387 linear | 5 | 4 | 0 | 8 |
| Transfer S387 Lanczos | 4 | 2 | 0 | 11 |
| Transfer S390 linear | 5 | 3 | 0 | 9 |
| Transfer S390 Lanczos | 4 | 1 | 0 | 12 |

Across all 58 originals each variant lost two correct development
estimates and one transfer estimate, gaining one correct development
estimate. Of four excluded tracks per set the revised rules gave one
correct, one ungradable and two absent in each. The development
ungradable addition was new. All 12 S341 deliveries remained intact.
No retuning or native changes. Keep the existing rejections.

## Reproduction

6c7d5f5 stopped after 34.37 s (207536 KiB) on nested tuple versus
JSON list equality before grading. At 5aaf5bb1d7d5009b37baffacc25390305fe3a8e1
compare serialized controls. Synthetic output repeated byte-identically.
All 78 prior control records and grades replayed exactly. Scoring twice
produced identical bytes. 161 Python tests passed. Pulses 1.71 s
(40580 KiB peak RSS), music 178.30 s (339468 KiB), score 3.13 s
(58268 KiB). Use S393 environment and an empty private directory.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s394_capture.py" --pulses
timeout 1800 python "$tools/apta_s394_capture.py" "$base" "$src/import" > retry.log
timeout 1800 python "$tools/apta_s394_score.py" "$base" "$src" "$(tail -1 retry.log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Pulses | 64ae1777e710f115bcdaf50398aeecc49ab2d9feb7edb082719c974018259794 |
| Capture | b47b03296f9fea025db751356a3c0180d92c35e8164c062b779684cb3e89c68a |
| Scores | 10051391be8a2eb6236ad68a8a51b38fe7af4b24430ace8cc41fc923450d8476 |
