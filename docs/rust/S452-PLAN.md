# S452 · Prior ablation diagnostic

Freeze against 110c7bfe6ffa3887aee83c865919cf33de4dd625. Hypothesis:
removing the 125 BPM prior restores missed 3/4 search windows without
losing any previously covered reference. Host-only exposed development.
Use S451's 740 clips and 16 GMD renders plus S446's 59 DJ and 119 DAT
whole songs. Same PCM checks, archived S341 stdout required for every row.
No independence or training-overlap claim. Preserve unknowns as exclusions
(25 unknown clip meters and one unsupported alignment).

Log the unweighted f32 normalized dot product in the temporary Rust
probe alongside each S451 weighted score. Freeze both first maxima
(ascending lags 19 through 140, strict greater, no positive winner counts
as unavailable) before opening grading references. No new output path.
Check weighted winners against Rust. Use S451 continuous window membership
abs(target / (5625 / lag) - 1) <= 0.025 on both, S446 reference BPM for songs.
Report paired gains/losses and changed winners by group. Require at least
one 3/4 clip gain and zero losses across all supported rows to consider
further work. Otherwise close direct replacement. No thresholds, retries
for musical failure, publication changes, new training or board work.

One worker, 3 GiB virtual memory, 1800 s per stage, S405 build and
S382 child timeouts. Synthetic checks before capture, commit clean source
before measurement. Integrity or resource failure invalidates the run.
Allow only documented technical repair and fresh output. Repeat scoring
with identical digest. Keep inputs and individual traces private.

Technical restart before grading. The first DJ input used song.wav,
changing the track header. Restoring S446 input.wav reproduced exact
stdout on that file. Repeat all inputs in a new directory with identical
checks. No winners file was written and no reference grades were opened.
