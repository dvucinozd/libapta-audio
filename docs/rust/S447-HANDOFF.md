# S447 handoff · 2026-12-19

**Paused after [S446](S446-AUDIT.md), commit 7182ffa on rust-rewrite.**
S447 has not started. S446 ran on the host only. The last confirmed
board state after S445F was Ruzina s312. Verify live state before use.

## What to preserve

- All 178 development songs produced an overview. 63 had no BPM.
  Beat-only delivery preserved all 69339 beats. All 14 grid disagreements
  had matching tempo. Withholding bar numbers hid 11 correct and 24
  failing assignments. Keep beat-only enabled pending independent evidence.
- Keep S341 as the musical control and S445F as the WAV performance control.
  All 12 draws met 60 s, one took 52.310 s. Defer timing changes.
- Work in libapta-audio and the separate ruzina-apta checkout on
  codex/apta-progressive-preview. Leave the Ruzina project untouched.

## Resume with actual USB records

First inventory the available USB records and their DAT, EXT and 2EX
tags. Use separate test copies, preserve originals and record hashes,
cue points and reference timings. The previous RAM fixtures do not
establish actual file loading. Run without --apta-ram-fixture.

| Imported overview | Imported grid | Expected behavior |
| --- | --- | --- |
| Missing | Missing | Generate overview and attempt native timing |
| Present | Missing | Keep overview and attempt native timing |
| Missing | Present | Generate overview and preserve imported timing |
| Present | Present | Preserve both and skip redundant analysis |

Check both display and transport, including cues, SYNC, Quantize and
track replacement. Issue PLAY before EOF, during finalization and near
publication. Verify no late result, cancellation within 50 ms, early
preview within 5 s and final draw within 60 s where applicable.
Record audio errors separately from boot and restore.

Before temporary COM3 work verify the signed s312 recovery image and
the current board identity. After every trial restore Ruzina s312 and
confirm ota_0 keep ESP_OK, expected build, controller, media and idle decks.
Keep musical changes separate for S448.
