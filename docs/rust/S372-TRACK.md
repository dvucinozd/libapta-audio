# S372 adaptive timing screen, 2026-12-14

Host development at 36f9269, using the [S341 control](S363-AUDIT.md).
The [S371 drift case](S371-DRIFT.md) motivated this test. All inputs
and prior disagreements were known. The two estimators are diagnostic
comparators with unknown training overlap. No listening, new training,
formal holdout, hardware measurement or change to the default detector.

## Result

The registered development screen passed. Only the known drift case
changed. All 51 other deliveries were identical, including the 43
passing grids. The rate gate retained S341 on those 51. The drift case
had 19/21 supported blocks and a 345 ms p90 minus p10 displacement.

| Comparison | S341 | S372 |
|---|---:|---:|
| Drift beat F1 against Beat This! | 0.616 | 0.964 |
| Drift beat F1 against madmom | 0.628 | 0.947 |
| Worst quarter across both models | 0.516 | 0.861 |
| Model passes across 26 pairs | 44/52 | 46/52 |
| Drift beat F1 against fixed DAT | 0.268 | 0.304 |
| DAT grid passes | 43/52 | 43/52 |
| DAT joint passes | 8/52 | 8/52 |

The drift case still fails the fixed DAT comparison. Model agreement
on a single known song cannot establish accuracy on unseen recordings.
Global tempo stayed at 125.99 BPM. Single-interval BPM ranged from
121.95 to 130.15 with up to 16 ms change between consecutive intervals.
Treat these as diagnostic interval values. Display smoothing, metadata
semantics, discontinuities, embedded cost and cancellation remain open.

Next freeze the tracker for a separate development collection with
independently timed variable-tempo songs and stable controls. Report
coverage and false activations, including tracks that never trigger
adaptation. Keep S341 unchanged pending transfer.

## Predeclared test

Use all 52 S356 deliveries with grids. No claim for the other 67 songs.
The constructor consumes only S341 output, duration and broadband
spectral flux on the same verified PCM. Freeze predictions before
looking up model events or DAT timestamps. Keep original scores.

* Require 96 beats. Partition at 32 beats, omitting a tail shorter
  than 16 from rate estimation. Reuse S371 eight-cycle correlation
  within ±5% of S341 at 0.01 BPM resolution. Require peak ≥0.20 in
  at least 70% of blocks, supported rate IQR ≥0.65 BPM and median
  absolute difference from S341 ≥0.45 BPM.
* Standardize flux within each supported block, clip to [0,4], smooth
  with [0.25, 0.5, 0.25] over 10 ms hops and interpolate at each
  possible beat. Dynamic programming maximizes summed reward over
  5 ms offsets within one period on either side. Subtract the squared
  step in units of 2.5% of period and 0.04 times squared offset in
  cycles. Forbid steps above 4% of period and out-of-track events.
  Across unsupported beats hold the preceding offset, with zero onset
  reward. A gap at the start has no prior anchor.
* Require mean supported reward improvement ≥0.20 and displacement
  p90 minus p10 ≥100 ms. Otherwise return S341 unchanged. Preserve
  global BPM, meter, count and ordinals. Derive local BPM from the
  next interval, using the previous interval at the last beat.

Require improved whole-song F1 and a passing grid against **each**
S370 model on the drift case. Use inclusive 70 ms matching, overall
F1 ≥0.80 and each time quarter ≥0.70. Veto any lost model pass
across the 26 paired recordings, lost DAT grid or joint pass, or
change to any of the 43 passing S341 deliveries. A separate set is
needed before any Rust implementation.

## Reproduction

Use the S371 private WSL environment, absolute tools directory and
a fresh private output directory. Set one BLAS/OMP thread, 3 GiB VM,
90 seconds per decode and 1800 seconds per stage. Keep all recordings,
predictions, references and individual scores outside Git.

```bash
set -e
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s372_track.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s372_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

Synthetic preflight found that isolated, one-bin impulses under tempo
modulation lacked periodic support. The test retains that fallback and
also verifies tracking of wider pulses. No tracker thresholds changed.

All 81 tests passed. Capture took 189.49 s with 363840 KiB peak RSS,
scoring 14.23 s with 51212 KiB. Repeating the changed song from PCM
and rescoring all 52 frozen outputs reproduced the results exactly.

| Binding | SHA-256 |
|---|---|
| Private protocol | 14798928fb8338f2ad3e581ed3a927945a6f9860963fb0b7ca18e4d639b7b636 |
| Frozen tracker | d9837b9132561f7956e767f26c9e778a9775ae42e7467998aa22754c47a3aed5 |
| Private capture | 6ab8fe0dc212ae786df2a8f72a92bd7e3d8da3f24f1b66c36deb3dd05d6ae57c |
| Private scores | 0dd089e2a95fd166d26321f09a5517bc1581145de897ec37869ab124ddfdcbff |
