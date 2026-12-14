# S378 beat evidence beside tempo gaps, 2026-12-14

Reject activation. The host-only filter kept eight correct additions
and two half-rate errors. It removed 112 correct additions, including
seven of the eight S356 track gains from [S377](S377-STABILITY.md).
It preserved all 92 original S341 deliveries and every S374 track pass.
No change to the default detector, Rust, firmware or board.

## Paired development results

The unit of a fill is one overlapping 12 s window every 3 s. Consecutive
missing windows form a run. Recheck all 191 recordings, inspecting the
26 that received fills. The 57 runs contained 170 windows. Unknown
clocks are excluded from accuracy and counted separately.

| Prior fill | Windows | Kept | Removed |
|---|---:|---:|---:|
| Correct | 120 | 8 | 112 |
| Half rate | 9 | 2 | 7 |
| Double rate | 8 | 0 | 8 |
| Other error | 15 | 0 | 15 |
| Unsupported reference | 18 | 0 | 18 |

| Supported abstentions | S374 passes | S377 passes | S378 passes |
|---|---:|---:|---:|
| S356 (58) | 19 | 27 | 20 |
| Candombe (30) | 28 | 28 | 28 |
| MIDI controls (4) | 1 | 1 | 1 |

Only six runs passed, all S356. Both surviving errors occurred in
one run. On that run the halfway-to-beat strength ratios were 0.42
and 0.52, overlapping the range on accepted correct fills. Weak
intermediate attacks do not establish which pulses are musical beats.

| Failed condition (overlapping) | Runs | Correct windows | Half | Double | Other | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| Missing flank | 27 | 70 | 2 | 2 | 7 | 13 |
| Neighboring rate | 18 | 36 | 2 | 0 | 11 | 0 |
| Phase agreement | 14 | 23 | 0 | 6 | 4 | 1 |
| Minimum strength or count | 0 | 0 | 0 | 0 | 0 | 0 |
| Alternating strength | 9 | 30 | 5 | 8 | 0 | 0 |
| Halfway strength | 24 | 42 | 0 | 0 | 5 | 18 |

Thirty runs had both flanks. All 27 edge runs had one. Six edge
runs met every applicable one-sided criterion, covering 15 correct
and one incorrect window. Removing the edge restriction alone would
still admit an error. No threshold was changed after scoring.

## Method and decision

Parent 2e9140d, previously examined S375 and S377 material. No new
training, holdout or independent musical annotation. Freeze PCM-only
evidence and decisions before reading references. Preserve bypass,
unknown and retained paths. Consider only proposed additions to
missing S374 estimates. If a run fails, leave its windows missing.

Take 12 s of PCM immediately before and after the union of the run's
windows. Compute S341 flux separately to exclude audio inside the gap.
For each side standardize broadband and bass flux independently and
clip to [0,4], then combine with weights 0.7 and 0.3. Test 64 phases
at the S377 median using the file origin. Maximize average peak within
±30 ms, excluding boundary pulses. Require at least six beats, mean
strength ≥0.65, weaker parity ≥60% of stronger parity and mean halfway
strength ≤75% of mean beat strength. Require both sides, circular
phase distance ≤0.18 cycles and adjacent observed rates within 1% of
the median. Use S374 scoring and check S377 replay. Require at least
one S356 gain over S374, no lost S374 passes, exact S341 preservation
and zero incorrect or unsupported fills, including both octave cases.

Before more filtering, verify whether the two octave-disputed S356
references agree with separate beat estimators on identical PCM.
Check passing controls too. Preserve disagreement as uncertainty.
Even a reference discrepancy would not solve the low coverage.

## Private replay

Use the S377 environment and archives in a fresh private destination.
One worker, 3 GiB VM, 90 seconds per decode and 1800 seconds per stage.
Keep audio, labels, decisions and individual scores outside Git.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s378_flanks.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s378_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

All 107 tests passed. Capture took 50.31 s with peak RSS 218048 KiB.
Scoring took 9.36 s with peak RSS 77724 KiB. Repeated scoring
reproduced all rows exactly.

| Private artifact | SHA-256 |
|---|---|
| protocol.md | a2e8dc8a2aad58811454b846357d6c5dd0b293e4d1c6a7092e8494f7071bd051 |
| capture.json | 85625b95211bbd97600befe750901acb7bc99e5751efe7a49c46e4d0ca632856 |
| scores.json | f6834fe6907b8a2cdd756b5b4e3e47b62f9384f7a5ca72ccd056c480a4ded66b |
