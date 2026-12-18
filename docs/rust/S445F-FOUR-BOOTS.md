# S445F four boots without peak profiling

[COM3 evidence](https://github.com/dvucinozd/ruzina-apta/blob/codex/apta-progressive-preview/docs/reviews/2026-12-18-apta-four-boots.md)
for 65082036. Removed [S445E](S445E-PEAKS.md) paired scans and timing
counters. Two full passes per deck while the other played. All 12
ten-minute PCM24 scans matched the reference hashes and met 60 s.
11 met 52 s. Deck 2 took 52.310 s on 02 once and 51.803 s on repeat.
Keep the strict timing gate open. All 32 early PLAY cancellations cleared
within 29.219 ms. No new playback packet errors, watchdog or underruns.
Ruzina s312 was verified after every cycle.

The subsequent review deferred further timing work. Continue with
[S446 host evaluation](S446-HANDOFF.md).
