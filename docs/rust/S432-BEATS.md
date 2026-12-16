# S432 optional beat-only native WAV delivery

Parent 831118852bfbc98ee3700e370ba437117b82fc38. Companion Ruzina
APTA parent 05927a0c508ae174faeec6fb0b4ef05b589a0e6b. Keep S341
DSP and normal builds unchanged. Opt in at native delivery only.
Omit native meter and ordinal from both banks so SYNC does not
use hidden bar numbers. Preserve imported grids. No device action.

Before accepting the host change require default replay parity on
59 S429 WAVs and the two S431 ten-minute click controls. For opt-in
require exact BPM, count, timestamps and per-beat BPM with unknown
phase on both banks. Check the Slint grid method as in S430.
Test mixed-provider SYNC, Quantize and Beat Jump. Report bar
coverage lost including correct 3/4. No inference accuracy gain.
One worker, 3 GiB VM for audio replay, 300 s build, 90 s children,
1800 s stage. Preserve failed attempts. Stop on integrity mismatch,
retry repairs only. Keep private audio and results outside Git.

The initial harness at 2f69c98 stopped before the first replay.
The executable copies lacked execute permission. Preserve the
attempt, copy file modes and restart both builds in a fresh folder.
No change to the consumer, inputs or comparisons.
