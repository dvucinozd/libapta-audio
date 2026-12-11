# Bass and harmonic changes for WAV phase ties

The [bar-accent trial](PRODUCT-WAV-BAR-ACCENT-PHASE-20261211.md)
found both phase hypotheses plausible on WAV 04. This follow-up tested
tonal change across phrase boundaries at the same two phases.

## Host method

The prototype compares normalized pitch-class energy before and after
every proposed beat in a bass range (45–250 Hz) and a harmony range
(130–2,200 Hz). It uses centered Hann windows and squared Hellinger
distance to measure changes in note content. For phrase periods of
three, four, six and eight beats, three disjoint song quarters predict
the boundary ordinal in the held-out quarter. The score is tonal
change on the predicted boundaries minus change elsewhere.

The frozen rule required a mean contrast of at least 0.06, an advantage
of at least 0.04, a win in three quarters and a positive lead in both
frequency bands. It could alter the proposed phase only if s306 had
already retained both supported hypotheses as ambiguous. The cue does
not identify a meter. The existing beat and tempo reference metrics
were reused, with audio-only inference ahead of reference scoring.

Synthetic preflight passed an on-beat phrase, constant harmony,
intensity-only changes and a case where bass and harmony favored
opposite phases.

## Known WAVs

At 142.023 BPM the reference-aligned phase scored 0.01234. The
half-beat rival scored 0.11169 and won all four held-out quarters.
The best rival phrase recurred every eight beats at the same ordinal
in all quarters. Its bass and harmony leads were 0.14099 and 0.05772.
The cue chose the rival. The resulting 1,077-beat grid
had zero matches against the frozen reference at ±70 ms. The
quarter medians of nearest-beat error were about 201–210 ms in
absolute value.

The other three music WAVs replayed their s306 results. Both
ten-minute controls retained 1,200 beats, 120 BPM and their expected
3/4 and 4/4 meters. Their beat and downbeat F1 versus s303 were
1.000 at ±20 ms.

## Separate development sets

| Pool | Complete references | Two supported phases | Actual s306 phase ties | Published grids before / after |
|---|---:|---:|---:|---:|
| 100 GTZAN source prefixes | 100 | 8 | 0 | 53 / 53 |
| 40 ASAP development piano renders | 39 | 3 | 1 | 23 / 23 |

This is separate, previously exposed development data. PCM hashes
were checked and the ASAP inventory excluded the formal holdout.
The case with incomplete reference stayed out of timing correctness
counts. The one actual ASAP ambiguity remained unresolved. Its
best score was 0.03204 with two quarter wins. Bass favored the other
phase while harmony favored the leader. In a separate shadow
check on the ten other two-phase cases, the rule chose four phases:
two passed the full reference criteria and two failed. Six were
withheld. No additional grid qualified on either pool.

## Known-clock ambiguous controls

All 24 separate generated 48-second inputs reached the PCM phase-only
s306 ambiguity at a supplied 120 BPM tempo. The percussion was
equally spaced on the beat and halfway between beats. The harmonic
layer independently controlled where the tonal transitions occurred.

| Tonal change | Outcome across eight fixtures |
|---|---|
| On the true beat | 8 correct choices, within 11 ms |
| Constant harmony | 8 abstentions |
| Halfway between beats | 8 wrong choices, about 239–243 ms from reference |

A stable harmonic boundary can be syncopated. This cue treated it as
beat evidence even when its temporal support persisted across all
quarters and both frequency bands. The host gates failed and the
candidate did not proceed to firmware or the COM3 trial.

## Local receipts

The frozen protocol and code, score receipts and private artifacts
are under `D:/AI/LIBAPTA/outputs/s309-harmonic-phrase-phase-20261211/`.
The 6-input owner/control, 100-prefix GTZAN, 40-input ASAP and
24-input generated runs took 19.39 s, 11.40 s, 5.27 s and 16.62 s
wall time. Their peak desktop RSS was 709,748 KiB, 129,160 KiB,
128,724 KiB and 362,304 KiB.

- Frozen cue SHA-256
  `123f784e6d7e857964cf9ba8f4c7067c245fe361145c8ff86083e3581b33a934`
- Music capture SHA-256
  `dd2fb74d605e9f86d7ea34dfc2dc4f66b81b63d36fdedd8376cf5f7ef1823e70`
- GTZAN capture SHA-256
  `4fe8bb2a0adc986b085ae370cbe74739cdb3d8053c9429cf81d001582ec050ee`
- ASAP capture SHA-256
  `01826a8486d41e6be9ff4b78261a8966f8a3d850e5332f0b568d1ed145612dbf`
- Generated capture SHA-256
  `ec3afb0dddbbec4b511a7bc6338e8df8fb5a40b914d1cca85b8ab574ec304b38`
