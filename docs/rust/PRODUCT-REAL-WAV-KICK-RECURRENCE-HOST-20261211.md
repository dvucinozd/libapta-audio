# Repeated kick waveform as evidence for beat phase

The [s314 host trial](PRODUCT-REAL-WAV-HARMONIC-FALLBACK-HOST-20261211.md)
recovered 129.84 BPM for the ten-minute 24-bit music WAV. Both phase
hypotheses remained supported. This follow-up kept their tempo and
anchors fixed and tested another audio signal to resolve the tie.

## Candidate

Use the mid and side of stereo PCM, downsampled to 2 kHz and filtered
to 35–160 Hz. At each proposed beat, find the largest local envelope
rise within ±24 ms and inspect the next 80 ms. Keep clips with a
sharp center-channel rise and at least twice as much energy in mid
as in side. Normalize the retained waveforms and compare their
shapes with a median template from the other three time quarters.
Unsupported beats contribute zero. A choice requires support on at
least 25% of beats in each quarter, average median similarity of
at least 0.65, an overall lead of at least 0.15 and a lead in all
four quarters.

The cue runs only if the second-harmonic fallback itself leaves two
supported phases. It uses no source identity, title, reference beat
or annotated meter to select a phase. The scored grid uses the
unchanged candidate phase anchor. The reference is loaded separately
after inference. Five generated preflight checks passed, including
input-order reversal, identical competing waveforms, nonrepeating
attacks and silence.

## Host outcome

The cue chose the phase with the more repeatable centered waveform
in all four quarters. Against the 1,298 in-range Rekordbox beats,
that grid matched **zero beats** at ±70 ms. Its median signed timing
offset by quarter was +213, +215, +218 and +221 ms. The outcome shows
that a repeated kick-like waveform can belong to the subdivision
relative to the exported reference.

| Phase | Q1 similarity | Q2 similarity | Q3 similarity | Q4 similarity | Beat F1 at ±70 ms |
|---|---:|---:|---:|---:|---:|
| Cue selection | 0.467 | 0.882 | 0.583 | 0.736 | 0.000 |
| Other hypothesis, s314 diagnostic witness | 0.000 | 0.000 | 0.007 | 0.000 | 1.000 |

The result kept 129.84 BPM, but failed the preregistered grid gate
of F1 ≥0.80 overall and ≥0.70 in every quarter. The four previous
music WAVs and two generated ten-minute controls retained byte-identical
receipts, including the previous tempo-only WAV. The harmonic-only
prototype remains the valid host result for this excerpt. This cue
was rejected and was never ported, built or tested on COM3.

The frozen local protocol, prototype, preflight, raw receipts and
scoring output are under
`D:/AI/LIBAPTA/outputs/s315-wav-kick-recurrence-20261211/`.
The candidate replay SHA-256 is
`fb4ae9c1083c95f2006d8080ff3929e6f3bf28d363b9ff59ed04f328aede1503`.
The six-WAV regression replay SHA-256 is
`094c73d63d33fd7d72c680b6ac8536ecb1509a40c25908662797cbea963ae152`.
