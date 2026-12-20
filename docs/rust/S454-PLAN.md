# S454 · Reference and pulse audit

Freeze on 96118f907e1c5acefb3582eeef70fdb5294ec0ea. Host-only descriptive
audit of exposed S350 annotations and S453 local peaks. No new detector,
label correction, tuning, holdout, song transfer or target trial.

Recompute S350 median BPM, completeness and steadiness on 48 kHz frames.
Require archive parity, ordered unique beats and downbeats on beats.
Check at least two downbeats with all successive ordinal gaps equal to
the annotated numerator and denominator four. Count local variation where
any of four time quarters lacks two intervals or its median interval
deviates by over 3% from the global median. Use interval midpoint.
Report representability by any integer lag 19..140 under S451 ±2.5%.
Require all checks including local stability for pulse interpretation.

Reproduce S453 35 triple and 180 quadruple no-peak cases. For supported
misses compare weighted winner and any positive local peak at rates
1/meter (bar), 1/3, 1/2, 2/3, 3/4, 4/3, 3/2, 2, 3 times reference.
Deduplicate bar and third for triples. Use the same continuous windows
and count representability per ratio. Also count any peak at quarter
median tempo to diagnose local variation on all misses. Report source
splits. Match supported triple misses in archive order to nearest supported
4/4 miss within 10% relative BPM from same source, without replacement,
ties by input order. Report unmatched. Keep all supported groups separate.
Coincidence is descriptive and cannot identify musical intent or justify
rate substitution. Do not select a correction from these counts.

Freeze hashes and tests before scoring. One worker, 3 GiB VM, 1800 s
per run. Repeat with identical aggregate. Stop on failed integrity or
resource checks, allow only documented technical repair. No per-track
artifacts in Git.

Preflight caught asymmetric rounding for 115 and 125 around 120 BPM.
Subtract before division to preserve equal-distance input order.
