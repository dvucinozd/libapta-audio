# S435 PLAY scheduling on P4

One diagnostic COM3 boot following [S434](S434-WAKE.md). The screen
has priority 4 on the same core as media (3) and PCM (2). Test whether
deferring the extra screen notification until media release reduces
preemption. Normal panel refresh continues independently. Same S341
DSP, S434 inputs and schedule. No default or priority changes.

## Decision

Keep the option off. Require S434 fingerprints, four draws below
52 s, 13 active cancellations below 50 ms, clean concurrent audio,
and improvements over S434 maxima of 29897 us for work and 41435 us
for the panel. The panel comparison failed. Stretch target 40 ms
also missed. No tuning on this run.

| Duration in us | S434 median | S435 median | S434 max | S435 max |
|---|---:|---:|---:|---:|
| Work stop | 22459 | 280 | 29897 | 19690 |
| Media release | 28237 | 20850 | 41026 | 39235 |
| Panel clear | 33527 | 37225 | 41435 | 44571 |

Only 3/13 notification attempts observed a waiting screen. From PLAY
to state sampling the median was 7201 us. Sampling to draw completion
took 19612 to 24760 us (median 21291). Waiting for physical refresh
added 1155 to 14510 us (median 7828). These are elapsed intervals,
including scheduling gaps. Medians need not sum to the total median.

In the slowest panel case, repeated USB PLAY, render started at
18698 us, sampled state at 20140 us, finished drawing at 42796 us
and observed refresh at 44571 us. READ completed at 3384 us and
returned at 19690 us, leaving a 16306 us gap. The intervals overlap.
These timestamps do not identify which task occupied every gap.
Next split the draw interval into UI updates, Slint rendering and
miniature waveform drawing. Use the S433 notification policy as control.

## Full tracks and controls

| WAV | BPM | Beats | Panel seconds |
|---|---:|---:|---:|
| 01 | 136.98 | 1369 | 50.270109 |
| 02 | 123.10 | 0 | 51.131717, 51.080389 |
| 03 | 126.00 | 1260 | 50.197847 |

The synthetic 3/4 load omitted 800 imported beats in RAM and drew
1200 native beats at 120 BPM with no meter in 31.971455 s. Both
extra click cancellations passed. The 4/4 import was preserved.
No optical, listening or repeated-boot qualification.

176 mixer samples including 242.352 s of playback control. No
workload skips, underruns or watchdog. Last skipped count during
the separate stopped firmware write was 1870. COM3 confirmed s312
kept in ota_0 with two ready media, DDJ-FLX4 and both decks idle.

## Evidence

Firmware 2f37284d6ada1cc1598985cba2759f0c286786d9 with S434 options
plus --apta-owner-wake and version s435-apta-owner. Companion verifier
dc0440ae7923a9a5259ba55098ae134bcf894e2b, verify_usb_soak.py --single
--cohort s435-apta-owner. Expected exit 1 for the panel comparison.
Target Clippy clean, 234 host tests passed with one manual benchmark
ignored, 13 verifier tests passed. S434 report reproduced byte for byte.

| Artifact | SHA-256 |
|---|---|
| Application | addf45c0f766f9548da370471da67211ac91310d81f77934301ce37222a2dc45 |
| Signed bundle | cfa3dfe972eb070e561c7d4432afcaa8213d50e7db6f982cd56a312532736a0c |
| COM3 | 7e92598516432db6e867fdeb19a7b41533347340f2fae96e573dc407e9173e86 |
