# S380 native envelope transfer, 2026-12-14

Host feasibility at 6be684a. Use the same 72 S373 recordings and
58 S356 abstentions. All are known development inputs. No training,
holdout, firmware, deployment, new output or device performance claim.

## Decision

Keep S341. The path screen failed despite better overall coverage.
All 130 PCM hashes and deliveries matched. Only 111 references support
scoring. The 19 remaining MIDI clocks are excluded per S369.

| Set | Supported | Python path | Native features path | Gained | Lost | Correct windows before / after |
|---|---:|---:|---:|---:|---:|---:|
| Candombe | 34 | 32 | 32 | 0 | 0 | 2547 / 2563 |
| mshoxxDB | 10 | 3 | 2 | 0 | 1 | 483 / 421 |
| BabySlakh | 9 | 5 | 7 | 2 | 0 | 509 / 540 |
| S356 abstentions | 58 | 19 | 28 | 11 | 2 | 2668 / 3040 |

On the 30 live abstentions both paths passed 28. S356 missing windows
fell from 738 to 153. Among the losses, one MIDI control with existing
S341 output switched to half rate in all 67 windows. The correct rate
was among the three peaks in all 67. One S356 loss switched to double
rate in 109 windows, with 104 top-three hits. The other had 102 other
errors and two gaps, with 92 top-three hits. These label-assisted counts
suggest that candidate selection deserves attention.

As a post hoc comparison only, take the median of observed path rates
per S356 song, round to hundredths and compare with the original modal
DAT BPM within 1%. Both methods pass 43/58, sharing 39 passes and
exchanging four each. No demonstrated improvement in single BPM
accuracy. Next test an abstention-only ranking decision against this
product metric with explicit rejection of ambiguous candidates.

## Method

The capture stages a private S350 harness with the S341 Rust source
and the 05927a0c adapter. The only instrumentation writes the first
two float columns to stderr after the final zero padding and before
normalization. Require the exact hash of decoded PCM and exact S341
stdout before considering the envelope. Neither labels nor reference
rates enter the local estimator. Freeze all captures before scoring.

S341 downsamples to 12 kHz and computes a 512-point spectrum every
128 samples. The initial half window is padded. Frame zero is centered
at the start, then each hop is 512 input frames at 48 kHz. Combine
the two averages as (10 × bass + 203 × upper) / 213 and retain bass.
This is the actual S341 feature representation, with a different
passband and scale from the original Python flux. The comparison
cannot isolate which frontend difference causes an individual loss.

The second stage still runs in Python. Use [S374](S374-TEMPO.md)
parameters at 93.75 Hz, using integer source coordinates for half-open
12 s windows stepped by 3 s. Interpolate lags up to 563 samples. Compare
against frozen S374 original events and repeat Python extraction for
S356 with exact S375 path parity. The three-peak measure uses labels
to pick a matching candidate. The actual path does not. Require
no lost supported path passes and no decrease in correct windows per
collection. Do not offset a paired loss with a gain elsewhere.

## Work and storage

For 600 s at 48 kHz there are 56251 native bins. The two-column
float32 export is 450008 bytes. The existing three-column allocation
is 675012 bytes. A native implementation could read existing bins
before normalization, subject to ownership and lifetime checks.
Exporting or retaining a second copy is not required by the detector.

The naive host path has up to 197 windows × 1041 rates and up to
196 × 1041 × 221 transition slots including invalid edges.
A uint16 predecessor table alone would take 408072 bytes. This is
a layout estimate, not allocated target memory. On a synthetic 600 s
pulse train all 197 windows emitted, and a separate WSL Python process
took 1.28 s wall, 0.43 s user CPU, 51188 KiB peak RSS including startup.
There is no target cancellation test. A future native implementation
needs bounded work slices inside correlation and decoding with PLAY
checks. Existing S341 telemetry cannot qualify this additional work.

## Replay

Use the S375 WSL environment, original inputs, private harness and
offline Cargo cache in a fresh private destination. One worker, 3 GiB VM,
90 seconds per decode or harness, 300 seconds build, 1800 seconds per
stage. Keep individual timings, paths and source identifiers outside Git.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s380_capture.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s380_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

112 tests passed. Repeated scoring reproduced all rows. Capture including
build took 280.09 s with peak RSS 484084 KiB. Scoring took 5.73 s with
83928 KiB. Host wall time per song for the Python tracker on native
features was 94 ms median, 150 ms p95, 212 ms maximum. This excludes
the instrumented Rust harness, whose median was 132 ms including export.

| Binding | SHA-256 |
|---|---|
| Private protocol | b338918ceeb5d9f609a1a2f9fa2dfe009c4a79d57a5171cc15d13e1d711913fb |
| Capture tool | cc54d900954cd1bc67dac7b7692351a975b2fe4546e23745a13b92b09dfc0e00 |
| Private capture | 463f06d3b8df2392fcfd886ef85818e82218c09cf4d5e994593fc8f74b7f45d3 |
| Private scores | 5bdccce0ee27f47200bf0df015a2a4feeff7351e03d8214652d2c5bb61d95a0c |
