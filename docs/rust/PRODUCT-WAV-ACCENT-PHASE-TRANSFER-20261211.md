# Coincident band accents for WAV phase ties

The [persistent-phase pilot](PRODUCT-PERSISTENT-WAV-PHASE-HOST-20261211.md)
retained two plausible phases on one of the four COM3 development WAVs.
This trial tested whether coincident bass and upper-band attacks
identify one phase when the previous rule abstains.

The host prototype retains the two original hypotheses and samples their
predicted beat positions. It measures the largest simultaneous
geometric mean of the two band onsets within ±35 ms of each predicted
beat, and takes the median for each song quarter. The pre-registered
rule requires three quarter wins and at least a 10% geometric mean
advantage. Only an original ambiguity invokes the rule. Tempo, phase
coordinates and reference scoring follow s306. Separate synthetic tests
passed for coincident versus interleaved energy, a reversed quarter,
band gain invariance, ambiguity and a missing band. The s306 synthetic
phase-slip tests also passed.

## Four music WAVs and two controls

The fourth WAV stayed at 142.023 BPM with both phases supported. The
accent rule split two quarters for each phase. Its 1.93% aggregate lead
favored the alternate phase, which had F1 0 against the frozen
reference in the previous diagnostic. The original, reference-aligned
phase had F1 1.000 in that diagnostic. The candidate withheld the grid.
The three existing publications and both ten-minute 120 BPM controls
replayed exactly. Controls retained 1,200 beats, meter and beat/downbeat
F1 1.000 at ±20 ms. The music host gate failed.

## Separate Ballroom development check

All 40 canonical WAVs of the [prepared Ballroom development split](BALLROOM-NATIVE-DEVELOPMENT.md)
were evaluated against their dense annotated beats (20 in 3/4, 20 in 4/4).
The loop verified each input against the prepared SHA-256, with zero
audio-file hash overlap with the four owner recordings and the two
controls. This is separate audio with prior project exposure, and the
formal Ballroom holdout stayed closed.

Both s306 and the candidate emitted 15/40 grids. Nine met the combined
tempo and timing gate (tempo within 1%, beat F1 at least 0.80 and F1 at
least 0.70 in each quarter at ±70 ms). The 3/4 group emitted 1/20 with
zero passes. The 4/4 group emitted 14/20 with nine passes. The
all-source mean beat F1, including abstentions, was 0.330 for both.
None of the recordings activated the tie-break rule and no previously
correct outputs were lost. The transfer gate required a correctly
resolved ambiguity and therefore did not pass.

A separate post-run diagnostic applied the identical accent rule
to all six Ballroom recordings where both phase hypotheses had enough
support, regardless of their original margin. It selected the same
phase as s306 in five and abstained on one. Four selected grids passed
the full reference gate. The fifth matched beats (F1 0.98) but retained
a tempo error of 1.17%. The accent score added no correct phase
selection on this subset.

## Decision and receipts

Coincident attacks did not provide additional reliable evidence for the
target ambiguity. COM3 was skipped. The rule and receipts are archived
locally under `D:/AI/LIBAPTA/outputs/s307-phase-accent-transfer-20261211/`.
The 6-input music run took 16.34 s wall time and 693,708 KiB peak RSS.
The 40-input Ballroom run took 5.46 s and 129,172 KiB peak RSS. These
resource figures apply to the desktop pilot.

- Frozen accent code SHA-256
  `beb9599b0080dd061d24cb9f2f268ff719398495de45fa32de4034af987c6469`
- Music capture SHA-256
  `1e5a04555f7ab548e71a391cbe9e54a4e601d94f6d1e3150d654bd2651373b30`
- Ballroom capture SHA-256
  `b1af3ae0030343066a46ba3bc7e9ea718b73575a3728bf3a4b6b5068764132be`
- Ballroom diagnostic capture SHA-256
  `6dbe34b7d9dabad8a836132b75e667df6a2cd1531b136658574e2ebbd1050176`
