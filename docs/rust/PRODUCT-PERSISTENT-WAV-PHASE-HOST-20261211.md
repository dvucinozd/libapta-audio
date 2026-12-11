# Persistent WAV phase hypotheses

The [two-band WAV pilot](PRODUCT-TWO-BAND-WAV-PHASE-HOST-20261211.md)
found a strong shared phase across the song even when the strongest
local peak was near the opposite subdivision. This follow-up compares
the two strongest full-song phase hypotheses on the same four
previously observed development WAVs and two ten-minute controls. The
spectral front end, tempo search and meter estimator are the s305
versions. The only candidate change is the phase admission rule.

## Host procedure

At the audio-derived tempo, retain two circular phase peaks separated
by at least 0.20 beat. In every quarter, find the strongest local
maximum within 50 ms of each shared phase. A surviving hypothesis needs
a local maximum at least 1.20 times the profile mean and at least 60%
of the quarter's dominant maximum in all four quarters. Rank survivors
by the geometric mean of the four peak ratios. If both survive, require
a relative 5% lead to publish one of them.

Before any real WAV inference, the synthetic preflight identified that
a 70% local ratio vetoed the beat that persisted under the stronger
offbeat control. The threshold was registered at 60% before freezing
the candidate for the real WAVs. The 5% ambiguity margin and the
absolute support threshold remained in force.

| Synthetic input | Host outcome |
|---|---|
| Silence | Withheld for lack of novelty |
| Steady pulses and alternating accents | 120 BPM with the expected beat phase from PCM |
| Stronger half-beat subdivision in the middle quarters, with known test tempo | Kept the original phase, 9.6 ms from expected |
| Equally strong half-beat subdivision throughout, with known test tempo | Withheld as ambiguous |
| Phase moved by one-third of a beat for the second half, with known test tempo | Withheld. The original phase lost support |
| Phase moved by half of a beat for the second half, with known test tempo | Withheld. The original phase lost support |

These are steady single-change controls. They do not establish that
every tempo change, short break or changing subdivision is identifiable
from the two aggregated phase profiles.

## Full-song comparison

The previous publications must reach beat F1 of at least 0.80, minimum
quarter F1 of 0.70, and tempo error within 1%. Labels are used only for
scoring and not for phase selection. Beat matching uses ±70 ms.

| WAV | Fused BPM | Full-song F1 | Minimum quarter F1 | Outcome |
|---|---:|---:|---:|---|
| 01 | 106.017 | 1.000 | 1.000 | 659 beats, no meter |
| 02 | 119.989 | 0.999 | 0.996 | 460 beats, no meter |
| 03 | 130.014 | 1.000 | 1.000 | 975 beats, no meter |
| 04 | 142.023 | — | — | Withheld because both phases survived |

WAV 04 had two persistent phase peaks about 214 ms apart. The stronger
shared phase scored 0.95834 on persistence, compared with 0.91279 for
the rival. Its 4.990% relative lead fell below the registered 5%
threshold. Reference scoring of the unpublished hypotheses gives
F1 1.000 for the leader and 0.000 for the rival. The ranking depends
on the section: a post-run, leave-one-quarter diagnostic switches the
winner when the first quarter is omitted. This supports evaluating
additional phase evidence before reconsidering the margin.

Both ten-minute controls retained 1,200 beats, 120 BPM and their
expected 3/4 and 4/4 meters. Beat and downbeat F1 versus s303 were
1.000 at ±20 ms. The host run used 19.09 s wall time and peaked at
693,244 KiB RSS. The full-buffer host pilot failed its four-WAV
admission gate and did not proceed to firmware testing or COM3.

The next experiment can keep the phase hypotheses and ask whether an
independent accent or periodicity cue breaks ties consistently across
sections. Test that cue on a separate development set with beat
annotations and genuinely persistent competing subdivisions.

The frozen protocol, selector, synthetic receipts and full comparison
are archived locally under `D:/AI/LIBAPTA/outputs/s306-phase-hypotheses-20261211/`.
The phase selector SHA-256 is
`1f4e24ebe15c4c498a85475b05e635f66ecfd6b9ba622dbb3bd63c8ae42ea5d7`.
The six-result capture SHA-256 is
`ecbe56aed9011e9449ecbefa53b6f842eba3caeefd7c5945646ddffb0c4a6956`.
