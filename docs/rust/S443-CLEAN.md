# S443 clean development profile

2026-12-17. **BUILD_ONLY_NOT_QUALIFIED.** The post-S442 review prioritizes
a usable device path before more PCM scheduling experiments. Preserve
S341 inference, S379 grades, C releases and normal board defaults.
[Companion build and verification](https://github.com/dvucinozd/ruzina-apta/blob/66d296cc1581a4d49b3c6ad0329c723c65503f09/docs/reviews/2026-12-17-apta-clean.md).

The new --apta-clean profile in ruzina-apta selects stopped WAV preview,
full-source analysis, [beat-only delivery](S432-BEATS.md), [local clear
and page deferral](S439-DEFER.md) and WAV/fill IRAM placement. It excludes
scripted PLAY and page changes, special handling of imported test grids,
wake experiments and the [S442 split policy](S442-HALF.md). Passive draw
measurement is selectable separately. Default builds still omit APTA.

## Evidence

- Firmware source e0cc51984919a503335ebf33e390e97ca083e043, verification
  66d296cc1581a4d49b3c6ad0329c723c65503f09, unchanged library pin
  14c2acf137a8c709ce04889b00d5b105d0230afa.
- s443-apta-clean application 4390112 bytes, SHA-256
  21baec5e2c73ebd368ae3d4e036086b0641feaf57c00a01262995f1b37f53598.
  Clean source, target build, placement checks and package verification passed.
  All five known injection or fixture markers present in S442 were absent
  from the linked S443 ELF. The PCM worker remained linked.
- Four target Clippy configurations passed. Host Rust tests passed 263
  with one ignored. 34 verifier tests passed. A new check requires both
  waveform and provisional BPM draw receipts by 5000000 us on all scheduled
  S438–S442 loads. All 115 archived pairs passed this check. Earlier
  failures remain recorded. No new board run, timing, listening or accuracy
  result. S312 was left untouched.

## S444

Measure actual work completion after accepted PLAY on each deck without
using the injector to generate the receipt. Keep the final publication
fence and distinguish work stop, owner release and local screen clear.
Verify missing and duplicate receipts fail. Freeze and verify the exact
instrumented build before any trial. Use 01/02/03 in varied order with
the opposite deck playing. Keep the 5 s preview, 60 s final and 50 ms
cancellation targets. Track 52 s separately. Check fingerprints, imported
priority, media changes, resource minima, USB error growth, underruns,
watchdog and stale results. Always restore and verify Ruzina s312.

Native waveform currently covers up to eight seconds of preview. Full
waveform, reliable downbeat and meter, MP3/FLAC analysis and independent
musical qualification remain open. No production activation.
