# Two-band full-song WAV phase trial

The [previous host trial](PRODUCT-STEADY-WAV-PHASE-HOST-20261211.md)
corrected the largest tempo error and left beat timing unresolved.
This pilot used the same four previously observed development songs,
the same frozen Rekordbox reference and the same 120 BPM ten-minute
3/4 and 4/4 controls.

## Host method

The PCM-only pilot computes positive log spectral flux at 12 kHz in
separate bass (22–250 Hz) and upper (250–5,000 Hz) bands. It measures
both bands individually and uses their equally weighted normalized
sum for the primary decision. The full-song tempo fit combines
autocorrelation with a nearby fine spectral peak. At that tempo it
finds a shared phase and the strongest local phase in each of four
disjoint quarters. The publication gate requires each local phase
within 40 ms of the shared phase. Reference scoring uses one-to-one
matches within ±70 ms, tempo error ≤1%, full-song F1 ≥0.80 and F1
≥0.70 in each quarter for the previous two publications and any newly
accepted grid. Labels are used only after PCM inference.

Preflight covered silence, unaccented and alternating-accent pulses,
and a one-third-beat phase discontinuity. The discontinuity was
rejected. The six-file host run took 16.28 s wall time and peaked at
693,620 KiB RSS. The full-buffer spectral pilot is a desktop
diagnostic and its resource measurements apply to that implementation.

## Full-song results

| WAV | Fused tempo | Fused F1 by quarter | Fused outcome |
|---|---:|---|---|
| 01 | 106.017 BPM | — | Abstained. Last-quarter phase was 42.7 ms from shared phase |
| 02 | 119.989 BPM | 0.996 / 1.000 / 1.000 / 1.000 | Emitted. Full-song F1 0.999 |
| 03 | 130.014 BPM | 1.000 / 1.000 / 1.000 / 1.000 | Emitted. Full-song F1 1.000 |
| 04 | 142.023 BPM | — | Abstained. Two quarters selected a near-half-beat rival |

Bass alone reached full-song F1 1.000 on WAV 01 and its local peaks
stayed within 10.7 ms of its shared phase. The upper-only tempo was
106.045 BPM and the maximum local phase offset was 122.8 ms. With the
two bands combined that offset fell to 42.7 ms. On WAV 04 all three
fits recovered the tempo within 0.1 BPM of the 142.02 reference, but
the fused dominant peak moved approximately 198–209 ms in quarters
two and four. Both ten-minute controls retained 1,200 beats, their
expected meters and F1 1.000 for beats and downbeats at ±20 ms versus
the s303 baseline.

## Shared phase versus local peak

A post-run diagnostic scored the already selected shared phase and
tempo for the two abstentions. It reconstructed their hypothetical
grids without changing inference or admitting either candidate. Both
hypothetical grids scored F1 1.000 at ±70 ms in all four quarters.
On WAV 01 the final-quarter median error was −45 ms. On WAV 04 the
quarter medians ranged between −12 ms and −1 ms. The latter recording
contains a peak within 5.4 ms of shared phase in each quarter, even
when the stronger quarter peak is almost half a beat away. The
shared-phase peak was 96.3% and 87.6% of the local maximum in those
two quarters.

The frozen candidate failed the host admission gate, so COM3 was
skipped. A follow-up should keep both phase hypotheses as evidence
through each quarter and test whether the same phase has persistent
support. A real phase slip and a stronger nearby subdivision need
separate synthetic cases. The above diagnostic addresses these four
recordings and leaves transfer to a separate phase-annotated
development set open.

The frozen protocol, code, traces and diagnostics are archived locally
under `D:/AI/LIBAPTA/outputs/s305-two-band-phase-20261211/`. The pilot
SHA-256 is `1e0a23ab039ccb01e76fa7e15c47e04b3a0498a1b3572fd88e06a47ac55c3ec2`.
The six-result capture SHA-256 is
`63d2e458cb00f51913cca36dd7c4ae841a7043fc6b3ffa0d9bc68cc6b305e16f`.
