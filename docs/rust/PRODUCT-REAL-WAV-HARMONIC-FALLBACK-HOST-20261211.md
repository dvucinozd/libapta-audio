# Harmonic period fallback for the ten-minute music WAV

The [s313 COM3 trial](https://github.com/dvucinozd/Ruzina/blob/018b9c668f02ffc10e975d2c778b327fc06a3474/docs/reviews/2026-12-11-legacy-wav-real-music-24bit.md)
used one 600 s stereo 48 kHz 24-bit music WAV. Its exact Rekordbox export
supplied 129.84 BPM and 1,298 beats within the WAV. The trial used the
spectral analyzer at LIBAPTA `817ffa7ac5de3cd253e1ea7630d4558d2449e71a`.
A host-only diagnostic copy replayed those same PCM samples through
the legacy WAV adapter and traced tempo and phase selection.

## Why both outputs were absent

The autocorrelation selected lag 43 at a score of 0.772448. The
strongest peak around its beat frequency in the pooled onset envelope
refined that estimate to 129.788 BPM. A 0.052 BPM error accumulates
about 240 ms of phase drift over 600 s. At that period, the two shared
phase peaks had local support of 1.058 and 1.083 in the first
quarter, both below the existing minimum of 1.2. The phase selector
returned `NotAvailable`. The caller propagated that error, discarding
the estimated tempo with the grid.

## Host repair trial

When neither phase has enough support, the prototype searches within
±0.5% of twice the estimated beat frequency in the same pooled onset
envelope. It interpolates the strongest peak, divides the frequency
by two and runs the existing four-quarter phase selector again.
Inference receives PCM only. The scorer loads the frozen reference
after the candidate output is captured. The phase thresholds and
meter estimator retain their previous behavior.

The fallback returned **129.84 BPM** and withheld grid and meter.
Both phases now had support in every quarter and their support was too
close for the existing ambiguity rule. Each phase was then scored as
a separate diagnostic grid at the recovered audio-derived period.

| Phase witness | Beat F1 at ±70 ms | Median matched error |
|---|---:|---:|
| More supported alternative, about half a beat away | 0.000 | — |
| Other supported alternative | 1.000 in every quarter | 9 ms |

The two witnesses expose the unresolved phase choice. The
prototype itself emitted zero beats. It failed the registered
host grid gate (overall F1 ≥0.80 and every quarter ≥0.70).
The prior four music WAVs and two 10-minute controls replayed
byte for byte, including the previous tempo-only outcome.

No DSP change was selected for the branch and the COM3 retest was
skipped. The 60 s and PLAY limits have no new measurements for this
prototype. This development case supports harmonic period refinement.
It still needs phase evidence that distinguishes the beat from the
subdivision before the grid can be published.

The local protocol, diagnostic Rust copy and private receipts are
under `D:/AI/LIBAPTA/outputs/s314-wav-phase-diagnosis-20261211/`.
The candidate replay SHA-256 is
`a266cb4afbdf608ce239bbacd84d4d6f20fc28eaf0912f867cdea9bc3c98e96c`.
The six-WAV regression replay SHA-256 is
`094c73d63d33fd7d72c680b6ac8536ecb1509a40c25908662797cbea963ae152`.
