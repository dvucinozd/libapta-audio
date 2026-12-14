# S375 tempo-level check on S341 abstentions, 2026-12-14

Host development at 0b5ddd1. Preserve every nonempty S341 result,
including BPM-only output. No change to production, beatgrid, phase,
meter, confidence or firmware. The experiment emits local BPM estimates
for evaluation only. No training or reserved material. Both collections
were previously examined and cannot establish independent transfer.

## Decision

Reject activation. All 92 existing S341 deliveries remained identical.
Of 99 abstentions, 92 had supported clocks. The candidate selected 55
paths. Of those, 40 passed, 10 failed and five lacked supported clocks.
It lost eight passing S374 paths and fixed neither MIDI octave error.
On every supported selection the winning scale was 1. The multiband
rule acted only as a filter on these paths.

| S341 abstentions | All | Scorable | S374 passes | Preference alone passed/selected | Multiband passed/selected |
|---|---:|---:|---:|---:|---:|
| Candombe | 30 | 30 | 28 | 28/28 | 28/28 |
| MIDI controls | 11 | 4 | 1 | 0/2 | 1/3 |
| S356 | 58 | 58 | 19 | 16/31 | 11/19 |

Selection denominators in the table include only supported references.
On S356 the eight lost passes were withheld for insufficient margin
(five) or agreement (three). On the two MIDI octave failures, 58
half-rate windows and 78 double-rate windows persisted.

### Exploratory upper bound

After scoring, try each of 0.5, 1 and 2 on every S374 path using
the same scorer and range limits, ignoring selection gates. Count a
song once if any scale passes. This label-assisted calculation is not
a predictor. The maximum is 24/58 S356 (19 unchanged, three halved,
two doubled), 3/4 supported MIDI controls and 28/30 live performances.
Of the 34 S356 failures no scale can recover, 21 lacked coverage.
The other 13 warrant checking local candidate recall and changes of
tempo level within songs. Avoid another whole-track threshold search.
Keep the original S341 output, and evaluate any new rule separately
before attempting phase tracking.

## Method

Use the [S374](S374-TEMPO.md) paths from the 72 S373 recordings and
run that frozen estimator on the 58 abstentions among 119 S356 songs.
Check PCM hashes on every fallback and require byte-identical raw
deliveries on every bypass. Capture decisions before scoring.

* Derive a second signal from log spectral RMS across eight bands
  bounded by 25, 100, 250, 500, 1000, 2000, 4000, 8000 and 16000 Hz.
  Use mono, 48 kHz, 40 ms Hann windows and 10 ms hops. Standardize
  in each S374 window, clip at ±3 and recenter.
* Compare half, unchanged and double rates in 40–300 BPM. Weight
  normalized multiband correlations at one, two and four periods by
  0.20, 0.30 and 0.50. Add a Gaussian preference of height 0.15
  centered at 115 BPM with natural log width 0.4. Compare the same
  selection procedure using the preference alone.
* Require S374 estimates on 80% of windows and 70% in each time
  quarter. Select a single scale for the song by median score with a
  margin of at least 0.03 and agreement in at least 60% of supported
  windows. An out-of-range rate scores −1 and disqualifies the winning
  scale if it occurs anywhere. Keep missing windows missing.
* Use unchanged S374 local scoring including window support, ±2% rate
  tolerance, 80% overall and 70% per quarter. Use S373 expert and
  supported MIDI references plus S356 DAT beat times. The latter are
  fixed clocks and can disagree with the actual audio. These local
  scores do not replace the original S356 whole-song scores.

The development gate requires at least 24 of 30 live recoveries, no
lost S374 passes, no failed or unsupported new track, and one corrected
MIDI octave error. Count a predominant octave error when over half of
scorable windows are half or double tempo. A rejected or unknown track
does not count as a correction.

Synthetic preflight exposed a bias. For a repeating two-second pattern
with no shared internal pulse the slower hypothesis matches both its
two- and four-cycle lags. The regression test records this limitation
and separately checks a consistent 500 ms pulse. No detector change
followed preflight.

## Private replay

Use the S374 private WSL environment, frozen archives, S356 inputs and
a fresh output directory outside Git. One CPU worker per stage, 3 GiB
VM, 90 seconds per decode and 1800 seconds per stage. Preserve all raw
results and individual scores outside the repository.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s375_octave.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s375_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

All 94 tests passed. Capture took 279.15 s with peak RSS 507628 KiB.
Scoring took 9.29 s with peak RSS 77176 KiB. Repeated scoring matched
all saved records exactly.

| Binding | SHA-256 |
|---|---|
| Private protocol | 1a034dd728d2955b65833a2c0ea62cef09fbd48b6fb97d3a0f5fe32ddb3d3dde |
| Candidate | 61c5900e123b79217541c50637678ffcb2a7b8b250165389e8dba846d7d30024 |
| Private capture | 1048004d71facde65c660e74870c597686a43eab860122d1bf8b0b4ef3ef9705 |
| Private scores | 479ce5b544893941e2d2ca74b39dabb0db0444c7ded4a9d252b00b94cfa891f9 |
