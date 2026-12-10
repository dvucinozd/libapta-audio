# Steady WAV phase and half-tempo host trial

The [gridless COM3 trial](https://github.com/dvucinozd/Ruzina/commit/6fcbda80)
confirmed that Ruzina can publish a native beatgrid with unknown meter.
Two of the four development WAVs yielded grids, with poor agreement with
the frozen Rekordbox timing reference. The exact host baseline is
LIBAPTA `23345b124fee7cd6e5f1459e9a1fe2dd6888ed46`. The real recordings
and their reference were already used in development.

## What went wrong

The baseline detects attacks using positive changes in the mean absolute
PCM amplitude. It selects a lag from the first 3,072 envelope bins
(16.384 s at 48 kHz), follows strongest nearby attacks and fits the period
between the first and last supported attack. This can follow a consistent
off-beat peak, and a small period bias then accumulates across the track.

- On the first published grid, 105.98 BPM is close to the 106.00 BPM
  reference. The strongest reference-aligned peak in the broadband trace
  within ±192 ms was 80 ms late. The stable-grid residual to the nearest
  reference beat moved from a median of +89 ms in the first quarter to
  +134 ms in the last. The local positive spectral flux peak in the
  250–2,000 Hz band was 10.7 ms early.
- On the other published grid, the weighted broad-envelope correlation
  peaked near 71 BPM in the same 16.384 s observation window and near
  142 BPM across the whole file. The diagnostic 2–10 kHz spectral flux
  ranked the higher pulse first in both windows and peaked about 5.3 ms
  before the reference beat when averaged around annotated events.

The spectral measurements are a reference-aligned diagnostic. They do
not demonstrate that a label-blind phase estimator can recover those
positions from the PCM.

## Host repair and decision

The registered prototype uses square-root compression of per-bin
absolute sample differences, positive novelty, lag correlations pooled
across the head, middle and tail, and a whole-track least-squares line
through observed attacks. It keeps the existing continuity and meter
thresholds and derives all outputs from audio. The comparison used the
same legacy WAV reader, LIBAPTA finalizer and delivery geometry as s303.
The host gate required both previous publications to retain a grid
within 1% of reference BPM and reach beat F1 of at least 0.80 at ±70 ms.
An additional publication had to clear the same thresholds.

| Development WAV | Reference BPM | Baseline BPM / F1 | Candidate BPM / F1 | Result |
|---|---:|---|---|---|
| 01 | 106.00 | 105.98 / 0.000 | 106.08 / 0.481 | 317 matches of 659 reference beats |
| 02 | 120.00 | Abstained | Abstained | No grid |
| 03 | 130.00 | Abstained | Abstained | No grid |
| 04 | 142.02 | 70.95 / 0.195 | 142.04 / 0.064 | 69 matches of 1,077 reference beats |

WAV 01's candidate residual moved from +32 ms to −182 ms from the first
to the final quarter. WAV 04 recovered tempo but its residual started
at −74 ms and reached −119 ms. Pooled tempo evidence addresses the
octave error. A first-difference envelope and linear fit still allow a
wrong phase and drift.

Both ten-minute WAV controls retained 1,200 beats, 120.00 BPM and their
original 4/4 and 3/4 meters. Beat and downbeat F1 versus baseline were
1.000 at ±20 ms. The candidate passed 31 release library tests, with
two external-oracle tests ignored. Clippy flagged the prototype's use
of a slice API newer than the library's Rust 1.81 MSRV.

The host gate rejected the candidate. Keep the existing firmware and
Rust DSP path. COM3 testing of this candidate was skipped. The source
prototype, registered protocol, host outputs and reference-aligned
diagnostics are archived locally under
`D:/AI/LIBAPTA/outputs/s304-steady-grid-host-20261211/`. The saved
candidate patch SHA-256 is
`997c78ee791a2a8f7e5e18f4a41d7d55622445ecf3b9721d09da8ae810445847`.

A follow-up can evaluate a bounded multi-band onset front end that
keeps bass and mid/high transient evidence separate. At a fixed tempo,
compare multiple phase hypotheses in disjoint windows and require
agreement over the track before publishing. Measure octave selection
and phase separately, and test the front end on another development
cohort before an ESP32-P4 port. The diagnostic FFT is a host reference
for selecting a cheaper filterbank implementation.
