# S448 · Disputed pulse alignment, host development only

Baseline 8f8aedf3, frozen S341 outputs and S446 scoring. Keep the 178
original grades and 88 passing grids. No detector change, training, new
acceptance data, board use or inference of release accuracy. Stop on
any identity, grade or coverage mismatch. Keep per-track data private.

Separate unwrapped drift from nearest-beat wrap. Compare equal-index
timestamps with a single initial index offset at the first estimated beat.
Use actual DAT or S429 projected timestamps, omitting unmatched edges.
Flag absolute Q4 minus Q1 median change over 70 ms. For the remainder,
test half-period ambiguity by comparing S341 midpoints with the reference
under the S370 gate. Test a fixed delay by subtracting the first-quarter
median residual and checking Q2–Q4 separately (each F1 >= .70). These
are reference-dependent diagnostics only. Report overlaps and original
whole and quarter grades. Separate first-beat numbering on passing grids.

Use prior S370 estimates and waveform-lag attribution for nine S356
disagreements. For DJ use S366 Beat This! final0 and madmom on the five
disagreements and first five passing grids in S429 order. Feed only audio
to estimators. Freeze events before comparison. Require both models to
meet whole F1 >= .80 and every quarter >= .70 at 70 ms. Allow overlapping
support for estimate, midpoint and original projected clock. Abstention
does not assign blame. Model training overlap unknown. One job, 3 GiB
virtual limit, 1800 s per stage, 90 s decode. Retry infrastructure only.
