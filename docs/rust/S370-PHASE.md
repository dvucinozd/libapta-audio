# S370 full-song phase audit, 2026-12-14

Host development only, parent 2c59437. Preserve [S341](S363-AUDIT.md)
at 43/52 passing S356 grids. No new detector, thresholds, training,
listening, holdout, board or product change. Model training overlap is
unknown. Agreement indicates timing support, not annotated truth.

## Method

The pre-score hypothesis was that four large phase discrepancies
persist throughout the song. Keep the four waveform-lag-sensitive
failures separate from the five remaining failures. Reuse 17 passing
grids with meter from [S366](S366-BAR-AUDIT.md) as selected controls.
The other 26 passing grids enter the Rust trace only.

On all nine failures use the same verified PCM, Beat This! final0 and
madmom eight-model RNN plus DBN as S366. The selection uses prior
verdicts. Inference sees audio only. Freeze beat timestamps before
comparison. Test four targets independently, retaining overlaps and
abstentions. Use S341 beat times, midpoints between successive S341
beats, unmodified DAT, and DAT minus the S363 waveform lag. The last
target is a sensitivity check only. Require both estimators to achieve
beat F1 at 70 ms of at least 0.80 overall and 0.70 in each time quarter.
No extra BPM test is applied to model events. Never move an output
or use the reference to choose a detector setting.

## Results

Both estimators favor S341 across all four large phase disputes. The
discrepancy with Rekordbox persists but the evidence points toward
reference phase errors. Neither model supports the midpoint or either
DAT target on those four. Across eight S341 comparisons, whole-song F1
is at least 0.89 and every quarter exceeds 0.72. Do not reverse phase,
retune the selector or reclassify the historical scores.

| Group | Count | S341 | Midpoint | DAT | Lag-adjusted DAT | No dual support |
|---|---:|---:|---:|---:|---:|---:|
| Selected passing controls | 17 | 15 | 0 | 13 | 15 | 2 |
| Clock sensitive | 4 | 2 | 0 | 0 | 1 | 2 |
| Large phase disagreement | 4 | 4 | 0 | 0 | 0 | 0 |
| Accumulating drift | 1 | 0 | 0 | 0 | 0 | 1 |

Columns overlap. Two controls also lack dual support, so abstention
does not identify a detector error. On the drift case both estimators
score about 0.62–0.63 against S341 and about 0.25–0.28 against DAT.
Next compare local inter-beat intervals and cumulative residuals on
the same PCM. Check the two estimators against each other before
inferring a tempo change or constant-rate error. Preserve unknowns.

## Rust attribution

A separate pre-score trace copied the S350 host harness and S341 DSP
into a private build. Only stderr logging was added. Verify the input
PCM and exact stdout against S356 before attributing a decision.
All 52 reproduced. The [phase selector](../../rust/src/spectral_grid.rs)
considers up to two pooled peaks, separated by at least 0.2 cycles.
Each requires a nearby peak within 50 ms in every quarter, strength
at least 1.2 and at least 60% of the local best. With two qualifying
peaks it compares the product of relative strengths. A close tie
can withhold the grid. The grid uses one anchor and period throughout.

Classify the losing peak as a midpoint if its separation from the winner
is within 70 ms of half a cycle. Count the first failed quarter only,
giving the absolute floor precedence when both conditions fail.

| Original verdict | No midpoint | Below floor | Below relative minimum only | Passed support but lost comparison |
|---|---:|---:|---:|---:|
| Pass | 2 | 7 | 15 | 19 |
| Fail | 1 | 2 | 3 | 3 |

The same rejection mechanisms occur on passing grids. Presence of a
midpoint alone would flag 41 of 43 passing grids.
Of the four large disputes, two midpoint peaks failed relative support
and two lost the product comparison. Relaxing either gate risks
moving beats away from both independent estimates.

## Private replay

Use the S363 WSL environment and the same adapter checkout at 05927a0c.
Use a fresh private directory, the locked S350 harness, S363 lag log,
S366 events and the Cargo cache. Keep all identifiers, events, traces
and audio outside Git. Set `tools` to the absolute tools directory and
`base` to the private replay root.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
timeout 1800 python "$tools/apta_s370_capture.py" "$base" features
timeout 1800 python "$tools/apta_s370_capture.py" "$base" events --features features
sha256sum events/*.json > frozen.sha
timeout 1800 python "$tools/apta_s370_trace.py" "$base" probe
python "$tools/apta_s370_phase.py" "$base" . "$(sha256sum frozen.sha | cut -d' ' -f1)"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

One CPU worker per stage, with trace and capture overlapping. Each
decode and harness invocation has a 90 s timeout. The trace stage
including offline compilation took 129.05 s with 293732 KiB peak RSS.
Capture took 561.86 s at 2426604 KiB peak RSS and DBN decoding
25.07 s at 2085404 KiB. All 72 targeted tests passed. A second
scoring pass reproduced the saved rows exactly.

| Private artifact | SHA-256 |
|---|---|
| protocol.md | de7b36bd3ce3f32ada57239b0bf6c1316aa24a038d9a6482c5b49fd1d02bfd36 |
| trace-protocol.md | b3687bf62bdd695fa8b7449e2d5dc88211ae89cec788e5d4db08d7d7dce9b271 |
| frozen.sha | fa28dfb6bcac99112d9dfc68c71b55684c791af357aa5e77dbcdbf765365617f |
| probe/trace.json | 4be156b1c2ac1b662fd5d8b27da49279a2ec71003fbe119b8d1bfec33f3a985d |
| scores.json | 5a0c83ac421f13892624f884c7df0f58db75e8412e762fa8ffcf90d4589eacc9 |
