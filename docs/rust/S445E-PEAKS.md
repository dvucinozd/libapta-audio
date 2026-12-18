# S445D/E optimized S24 waveform

[COM3 measurements](https://github.com/dvucinozd/ruzina-apta/blob/codex/apta-progressive-preview/docs/reviews/2026-12-18-apta-peak-timing.md)
on 2026-12-18. The firmware now skips S24 samples whose signed high
byte bounds their magnitude below or at the existing column peak.
All 1398 host peaks matched the independent oracle. Beat and BPM outputs
were unchanged. No libapta DSP change.

Both deck 2 trials with deck 1 playing met 52 s for three ten-minute
RAM controls. S445D had one new USB packet error and inconsistent
fixed-order timings. S445E e62ef04f alternated timing order and passed.
Across 987 pairs the peak calculation took 134.813 vs 283.418 ms with
zero mismatches. Final draws for 01/02/03 were 50.623/51.048/50.277 s,
2.142 s earlier on average than S445C. All eight early clears were under
30 ms. No new playback packet errors on E. Ruzina s312 was verified
after each trial. Check both decks without profiling before promotion.
