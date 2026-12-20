# S466 · Interpolated phase recovery

Freeze S341 (14c2acf137a8c709ce04889b00d5b105d0230afa). Only after
the fundamental returns no supported peak, retry with symmetric three-point
parabolic offsets clamped to half a cell for both shared and local maxima.
Use circular distance, the same 50 ms radius, peak strengths and ambiguity
rules. Use the refined shared anchor only on successful recovery.
Keep original decisions on ties, ambiguity and failed recovery. No change
to accepted grids, harmonic search or native meter policy.

Preflight symmetric, wrapped, shifted and 50 ms boundary tests and synthetic
120 BPM before real capture. Require 422 beats on S365 04 in all four S465
paths, preserve emitted controls within each input and report tempo changes.
Replay exposed S446 controls (59 DJ, 119 DAT), exact PCM identity and
baseline BPM and timestamps. Freeze predictions before reference scoring.
Use unchanged S429 grid and tempo checks. Veto any lost correct grid,
changed existing grid, new wrong grid or lost correct tempo. Withhold
promotion if inconclusive. No threshold tuning, labels in inference,
fresh holdout, hardware or production changes. Host only. One worker,
3 GiB VM per process, 1800 s per stage, repeat scores identically. Keep
per-track data private. Technical repairs only after freeze.
