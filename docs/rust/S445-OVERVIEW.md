# S445 native WAV overview

2026-12-18. Host and P4 build checks passed. No device installation.
The [companion implementation and reproduction notes](https://github.com/dvucinozd/ruzina-apta/blob/925bba235f61e80874444bfe09d9cf121a107247/docs/reviews/2026-12-18-apta-overview.md)
cover firmware source a4086140ea49a29fd0b5feb39cd508167d7bf2fd.
The S341 DSP pin and normal defaults remain unchanged.

With --apta-clean --apta-overview, full WAV reads also accumulate
up to 466 peak columns for the two Slint miniature layouts. A vector
holds 1864 bytes of column data at full width. No additional read pass.
An existing preview takes precedence. An imported grid skips spectral
analysis and retains its timing. With both, skip the job. A valid
waveform without tempo carries no transport authority.

All 1398 peaks on the three ten-minute PCM24 controls matched the
independent per-frame oracle on two host replays. With and without
the accumulator, 01 and 03 retained 1369 and 1260 beats respectively.
02 remained tempo-only at 123.10 BPM. Synthetic coverage includes
16 combinations of sample rate, channels and sample format. The host
suite passed 268 tests with two ignored, including the separately run
cohort. All 37 targeted Python tests passed. P4 build, placement and
package verification passed with --apta-passive, deferred UAC logs
and live resources. Application SHA-256
cce226f18ee0a817e90f2ce746700fa155a57e09f07b943a5f874d856f24e7f2.

## Next physical check

The archived USB 1 gridless controls still contain Rekordbox waveform
tags. Retain them as import controls. Use separate waveform-free test
copies before claiming native display or performance. Compare 187/188
count and peak digest with the host, verify the displayed miniature
after PLAY and replacement, and repeat [S444](S444-PASSIVE.md) timing,
memory and audio checks on both decks. Restore and verify Ruzina s312
after every device cycle. Detailed waveform lanes, Web Remote waveform
delivery and musical downbeat reliability remain separate work.
