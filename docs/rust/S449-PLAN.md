# S449 · DJ anchor lineage and PCM pulse diagnostic

Baseline b905321, S341 timings frozen by S446. Host development only.
No new model or DSP candidate. Verify the 60 exposed source identities,
workbench defaults, exported time and BPM, staging conversion, frozen
labels and bounds. Compare default equality without inferring reviewer
actions. Keep filenames, IDs, PCM, coordinates and track rows private.

Capture S363 spectral flux from hash-verified stereo 48 kHz WAV PCM for
all 50 S429 DJ grids without loading labels. Freeze envelopes before
scoring. Score five S448 disagreements and all 45 passing controls. Keep
the original F1 grades and anchor tolerance of 0.10 beat. Check reference
anchor proximity to the nearest actual S341 beat and midpoint separately.

Use existing S363 pulses (40 ms Hann, 10 ms hop, peak within 40 ms,
broad and 25–125 Hz bands). Exclude centres within 70 ms of a file edge.
Compare the exact anchor against the average of both half-beat neighbours
when available. For local context pair 16 reference beats nearest the
anchor with their following midpoints. Independently pair S341 beats
with following midpoints in each time quarter, requiring both timestamps
in that quarter. Need at least eight pairs per window. In each band take
the median paired difference. Require strictly equal direction in both
bands, otherwise abstain. A full-track vote requires the same direction
in all four quarters. Report direct and local votes relative to the
reference and track votes relative to S341. Do not equate clocks merely
because their tempos agree.

Stop this approach if any passing control gives ambiguous or opposite
full-track evidence or if the cases do not discriminate. No shifts,
regrading or post-hoc tuning. Separate disputed bar numbering. Stop on
identity or coverage errors and retry only implementation failures.
Single worker, 3 GiB VM, 1800 s per stage, WSL S446 environment.
