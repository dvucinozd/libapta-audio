# S445C deck 2 framebuffer checks

[COM3 evidence](https://github.com/dvucinozd/ruzina-apta/blob/codex/apta-progressive-preview/docs/reviews/2026-12-18-apta-deck2-pixels.md)
for 52046f2f on 2026-12-18. Same waveform-free RAM inputs as
[S445B](S445B-COM3.md). Deck 1 played during all three full scans.
01, 02 and 03 drew at 52.681, 53.240 and 52.454 s with matching beat
and overview fingerprints. 02 remained BPM-only for timing. No residual
pixels across 12 blank redraws. The final waveform remained present after
PLAY. Eight active PCM cancellations cleared within 30.455 ms. No mixer
underruns, watchdog or additional playback packet errors. Two USB packet
errors preceded playback. Ruzina s312 was verified on the first return.

The 60 s requirement passed. The 52 s target remains open. Compare peak
accumulation with a matched control before optimizing. Optical checks,
loading stripped files directly and musical qualification remain separate.
