# S447 · Real USB imports, 2026-12-19

[Original plan](S447-HANDOFF.md) · [Firmware evidence and replay](https://github.com/dvucinozd/ruzina-apta/blob/b37b5da91413509dc796efe9ebceced40531c5c9/docs/reviews/2026-12-19-apta-usb-imports.md)

One JC1060 COM3 boot of 2ecf9797, no RAM overrides, ten loads.
USB 1 supplied both decks. The two test records (7 and 15) remain on the
stick, with backups in S447-originals and D:/AI/LIBAPTA/outputs/s447-20261219.
No audio or catalog edits. Native beat-only output remains enabled.

| Imported data | Test | Software draw | Result |
| --- | --- | --- | --- |
| Both | 6 | Existing | Skipped twice, 800 beats, 400 columns |
| Grid | 7 | 29.930 s | 466 peaks, same 1200 beats |
| Overview | 03 | 43.097 s | 126.00 BPM, 1260 beats |
| Overview | 02 | 46.461 s | 123.10 BPM only |
| Neither | 01 | 46.840 s | 136.98 BPM, 1369 beats and 466 peaks |

Every applicable early draw arrived within 1.30 s. The two native grids
followed the 120 BPM master within 0.01 BPM and 1 ms. The out-of-range
120 to 80 BPM attempt stopped at 96 BPM. Hot Cue A recall, four-beat
Quantize loops and replacement were exercised. PLAY during USB read,
during finalization and 103 ms before the control publication interval
cleared within 29.338 ms, with worker acknowledgement within 4.415 ms.
No stale commit, watchdog, USB packet error or underrun in the playback
window. Each boot had one early detach and both idle uploads saw packet
errors. Ruzina s312 restored and verified on ota_0 with ESP_OK.

This is single-boot software evidence. Keep the repeated 52 s target
open and avoid optical, listening or new musical accuracy claims.

## S448 · Host first

Replay the [S446](S446-AUDIT.md) tempo-matched grid disagreements against
S341 on the same decoded PCM. Separate fixed offsets, phase ambiguity,
drift and uncertain references before changing the estimator. Preserve
correct grids, BPM-only decisions and imported precedence. Keep bar
numbers withheld until independently supported. No board change needed
for classification.
