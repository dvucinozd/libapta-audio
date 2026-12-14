# S367 • Blinded bar review

Skipped by user request on 2026-12-14. No human labels were collected.
No export or listening is required to continue development. The instructions
below document the archived pack only.
Keep S341 unchanged. This is exposed development material and the listener
may recognize recordings. The player hides source titles, original bar
positions, reference labels and model predictions. It uses S341 beat
timing, so this is a bar assignment check conditional on that grid.

From the [S366 cohort](S366-BAR-AUDIT.md), take 32 beats around each
of 25% and 75% of the beat count. Jitter the start by zero to three beats
and use half-beat boundaries. Shuffle the two blocks separately and
randomize the displayed phase independently per clip. Keep the private
key outside the player. The pack in outputs/S367 uses original stereo
48 kHz S16 samples. All 34 payloads and 1088 tick mappings were verified
against a fresh decode. Web Audio schedules looping music and optional
clicks on the same clock. Visual timing is a guide only.

Open index.html locally in a normal browser profile. Listen without
clicks first, then compare the four positions. Save one choice or
explicitly flag uncertainty or a misaligned beatgrid. Save after each
clip. Use the same browser and path for local storage. Export a JSON
backup before moving machines or clearing storage. File storage depends
on browser policy. Keep audio, private key, responses and reports out
of Git. An export includes the random bundle identifier and 34 answers
in clip order. The player supports incomplete backup and restore.

In WSL use the S363 private Python environment. Base is the private
rust-rewrite archive. Work in s367-20261214 with S367 key.json. Use
absolute paths. Do not regenerate the live key. For a new session only,
run the generator with a fresh key path and unused destination.

```bash
python "$tools/apta_s367_listen.py" "$base" new-key.json new-pack
python "$tools/apta_s367_listen.py" "$base" key.json review.json --answers "$answers"
```

A completed export is required for scoring. Reject wrong sessions,
invalid votes, incomplete pairs and duplicated quarters. Decode the
two selected positions to the original S341 ordinal. Only identical
definite choices count. A mismatch or either uncertainty or timing
flag leaves the song unresolved. Report disputed and control groups
separately. Compare to the frozen S366 outcome after voting. Do not
use one listener as a release criterion or silently replace labels.

Protocol SHA-256 `c6aca5ceaaeea145cae3f390272b3c84ad8e475a2a2ee81ce48a38c079a4e760`.
Live key SHA-256 `e3bec1bdfd6c076e9aa99f3d98a6ac75fb4e32427216a39a62a080e2850748c9`.
