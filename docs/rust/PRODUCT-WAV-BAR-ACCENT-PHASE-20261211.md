# Bar accent periodicity as a phase tie-breaker

The [previous coincidence test](PRODUCT-WAV-ACCENT-PHASE-TRANSFER-20261211.md)
retained ambiguity on the fourth COM3 development WAV. This host trial
tested whether repeating accents across multiple bars add enough
evidence to choose between the same two supported phases.

The prototype sampled bass and upper-band onset peaks around each
predicted beat. It grouped complete bars of three or four beats in each
song quarter and normalized the channels there. For each phase and bar
length, the means of three quarters predicted the accent pattern in the
fourth. The score is explained variance versus the local mean predictor.
The best three- or four-beat template per phase was compared. Admission
required a score of at least 0.10, an absolute advantage of at least
0.08 and higher scores in three or more quarters. Both phase receipts
were retained. Periodicity did not supply a meter to the result.

Synthetic preflight passed the original slip and ambiguity cases.
Additional cases covered a repeated accent pattern against louder
irregular subdivisions, equal repeated patterns, an isolated strong
quarter, a constant upper band and gain differences. Scoring used audio
only. Timing labels were joined after inference.

## Known WAVs

On WAV 04 at 142.023 BPM, the reference-aligned phase scored 0.01074
(four-beat repeat) and the near-half-beat rival scored −0.00049
(three-beat repeat). The 0.01123 difference and two quarter wins
were insufficient. The result remained ambiguous. The three
previously accepted music grids replayed exactly, and both ten-minute
120 BPM controls retained 1,200 beats, their original 3/4 and 4/4
and beat/downbeat F1 1.000 at ±20 ms versus s303.

## Separate real development pool

The source-domain GTZAN development inventory contributed 100
hash-verified, approximately 30-second source prefixes. Its dense
references covered all 100. The PCM-only s306 scan found 8 recordings
with two supported phases. All 8 cleared the earlier 5% persistence
margin, so no recording invoked the periodicity rule for publication.
The run retained 53/100 grids with 33 passing the combined tempo and
beat-timing gate. This is separate audio with prior project exposure.

A shadow diagnostic applied the exact periodicity rule to the eight
two-phase recordings. It chose two grids that met the reference gate,
three that missed it and abstained on three. These were diagnostic
decisions outside the production ambiguity branch and did not add
published grids.

## Separate ambiguous PCM fixtures

An additional 24 generated recordings explicitly provided two
equal-strength phase hypotheses. Each phase received the same
amplitude multiset per quarter. Ordering made one or both sequences
periodic over three or four beats. The phase-only test used a known
120 BPM reference clock and required all fixtures to reach genuine
s306 ambiguity before applying the frozen rule. All 24 qualified.

| Accent pattern | Outcome across eight fixtures |
|---|---|
| True phase periodic, halfway phase irregular | 8 correct choices, within 10 ms |
| Both phases periodic | 8 abstentions |
| Halfway phase periodic, true phase irregular | 8 wrong choices, 239–243 ms from reference |

The last group shows that a consistent pattern can occur on the
subdivision. Bar-accent repeatability supplies evidence about
accent structure and can favor the wrong beat phase even with the
tempo known. The candidate failed the music and separate host gates.
No firmware image or COM3 trial was run for it.

The protocol, code and local receipts are under
`D:/AI/LIBAPTA/outputs/s308-bar-accent-phase-20261211/`.
The 6-input music, 100-input GTZAN and 24-input fixture runs took
16.13 s, 9.25 s and 4.63 s wall time respectively. Peak desktop RSS
was 694,128 KiB, 128,348 KiB and 168,568 KiB.

- Frozen bar cue SHA-256
  `a0675e43dca394ca6041b516e5f9767457c5ac2e9962b1c022b37b86a6eed4c4`
- Music capture SHA-256
  `edcaba630f876b46664ca146e74166f9dde0b962117f63b5c057e2364fcec773`
- GTZAN capture SHA-256
  `f31d23705c855183ad31f334f5fecfc37947a349db8551c0f55cf5af85d56b81`
- Ambiguous PCM capture SHA-256
  `6875813bdadb43ba584354e042e0b175a121486e3d5b2c476e5a829c11fb4cc5`
