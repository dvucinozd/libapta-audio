# S455 · Does weighting remove the reference peak?

Base 3113c443cc750f90056e18c2187711b1979d2896. Descriptive host audit on
already exposed S350 clips only. Replay all 740 using the pinned S452
probe. Require original PCM and stdout, S451 weighted scores, both S452
winners and S453 weighted peaks. Keep both 122-score vectors and all
positive local peaks private. Construct before grading. No new selection,
training, threshold change, independent transfer, activation or target run.

Reproduce S454 timing checks and archived aggregate. Use the same supported
subset, all 16 triple and 107 quadruple misses plus all supported hits.
Report both, weighted only, raw only and neither by meter and source.
Account for unknown meters and unsupported timing. S453 plateau rules and
S454 ±2.5% reference windows apply to both. Report raw winner separately.

For raw-only hits use the highest raw peak in the reference window,
smaller lag first on ties. Extend its raw lobe on each side as long as
scores strictly decrease after the summit plateau. Exclude terminal
troughs unless at a search endpoint. A weighted maximum still inside
this lobe but outside the reference window is consistent with displacement.
Otherwise count local suppression. These are geometric descriptions,
not proof of physical peak identity. No raw peak in the window means the
miss predates weighting. Do not equate this with a missing audible beat.

If most of the 16 already miss before weighting, prioritize onset evidence.
If most have a raw peak, investigate preserving raw peak locations with
weighted ranking. A tie remains inconclusive. Keep global prior removal
closed. No tuning or musical retries. Fail closed on integrity problems,
allow only documented technical repair. One worker, 3 GiB VM, 1800 s
per stage and S382 subprocess cap. Synthetic tests and clean committed
source before replay, pin capture before scoring and repeat scoring
byte for byte. Commit only aggregate evidence.
