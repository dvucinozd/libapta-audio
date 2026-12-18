# S445B waveform-free RAM controls

[Device evidence](https://github.com/dvucinozd/ruzina-apta/blob/codex/apta-progressive-preview/docs/reviews/2026-12-18-apta-overview-com3.md)
for firmware c1fb03ca9bddca9a7f47d3bd1a9189b1259da7ab on 2026-12-18.
The diagnostic omitted imported waveforms in RAM before admission. USB
originals stayed unchanged. Nine stripped analysis file copies were also
prepared offline. The board used the RAM variant.

All three ten-minute WAVs on deck 1 matched the host peak hashes before
and during playback and preserved S444 beat fingerprints. 01 and 03
kept grids, 02 kept tempo only. Final draw times 52.096, 52.898 and
52.101 s met 60 s and missed 52 s. Eight actual PCM interruptions
across both decks cleared within 30.061 ms. No mixer underruns, watchdog
or new playback packet errors. Four USB errors predated playback.
The first return aborted. Recovery confirmed Ruzina s312 on ota_0.

Repeat full scans on deck 2 and verify replacement pixels. Optical
inspection, actual stripped-file loading and musical accuracy stay open.
