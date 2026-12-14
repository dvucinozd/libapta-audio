# S406 native lag competition

Parent c206eec. Host diagnostic on 94 S405 native deliveries, all
17 tempo-only and 77 grids. Keep unsupported charts separate, preserve
the seven tempo-only disputes and distinguish the two supported by
both offline models. Exposed development data only. No label inputs
to capture, training, threshold tuning, release or firmware changes.

Test whether the native lag winner suppresses a competitive reference
period before refinement. Instrument a private S350 harness via the
pinned S380 source. Record normalized correlation before and after the
existing prior on every integer lag 19–140. Positive local maxima
include endpoints, ties favor the first lag. Sort by descending score,
then ascending lag. Compare raw and weighted ranks. The tempo prior
can change ranking. A raw winner is not a proposed replacement.

Independently replay the native fundamental search at up to three
weighted peaks on the same windowed bins, without feeding any result
back. Use Rust search and refine_bin and the original rounded ±2.5%
bounds. Require exact first winner and refined millibpm parity with
S405, PCM identity, and S341 stdout parity across all 94. Freeze all
scores and searches before reference access. Use S405 clocks, labels
and model evidence. Report whether a reference is reachable to 1%
within the first search including ±0.5 bin interpolation, its best
local peak rank under the same geometry, and actual refined matches
in the top three. Geometric access is only a ceiling. Separate already
correct controls from disagreements. No rule selected from this audit.

Single worker, 3 GiB VM, 300 s build, 90 s per child, 1800 s stage.
Stop on integrity error, retain failed evidence and retry only after
repair. Keep per-track data private. No automatic tempo multiplication.
