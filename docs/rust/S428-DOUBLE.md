# S428 archive-only doubled rival diagnostic

Parent bc4da34a4ac4f847671414ab94414d87b952f589. Use the exposed
S427 outputs at most 100 BPM with an S398 candidate within 1% of
twice the selected rate. Freeze evidence before replaying grades.
Expect ten chart half rates, five chart matches and six DAT matches.
No fresh audio, training, holdout, hardware or output changes.

For target twice the proposal record S398 rank and S380 fractions
of windows supporting it by path, strongest peak and any peak,
within 1% including silent windows in the denominator. Record first
native weighted scan rank reaching the target per S406 and first
actual hit within 1%. Keep actual doubled proposal and nearby local
candidate grades separate. Compare against S403 and S426.

Use S421 lags on DAT. External S427 preserved ordered scan widths
and rounded millibpm but discarded lag numbers. Enumerate lags
19–140 with identical S406 width and compatible rate, allowing
half-bin refinement and half a millibpm rounding. Zero rate gives
no rate constraint. Retain all possibilities. Mark first access
uncertain if compatible lags disagree on first reachable rank.
Cross-check known DAT lags. Never infer absence beyond rank three.

Report ranges by family and speed error, plus joint collisions of
local rank, native access rank and hit rank. A useful stronger
signal needs all half errors strictly above controls, or earlier
ranks with missing last. Missing access evidence is inconclusive.
On overlap close this direction without fitting or switching rates.
One worker, 3 GiB VM, 1800 s per stage. Preserve failures, stop on
integrity errors, retry repairs only. Keep records private.

Preflight at 25219bd stopped before grading on a missing synthetic
PCM identifier. Preserve the log and add the fixture field only.
Keep the frozen capture, comparison logic and population unchanged.
