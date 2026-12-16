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

## Result — host checks passed, option remains off by default

Ruzina APTA 4792177d0f3d5f1f6b2af0682ae85b4b30b3591d added
`--apta-beat-only` to the legacy build and the corresponding Cargo
feature `idf-apta-beat-only`. It applies at native WAV delivery
before the two banks are populated. It has no effect on imported
grids. S341 still computes its original results. Keep the pinned
05927a0c companion for historical S430 capture reproduction.

| Input | Songs | Final BPM | Grids | Beats retained | Meters omitted | Bar lines removed |
|---|---:|---:|---:|---:|---:|---:|
| DJ | 59 | 54 | 50 | 41670 | 15 | 3213 |
| Synthetic 4/4 | 1 | 1 | 1 | 1200 | 1 | 300 |
| Synthetic 24-bit 3/4 | 1 | 1 | 1 | 1200 | 1 | 400 |

Both banks matched. All default results matched frozen bytes.
All 44 already unmetered DJ outputs stayed byte-identical in the
opt-in run, including four tempo-only and five abstentions. The
extracted Slint grid method kept imported phase zero highlighted
and selected ordinary lines for all opt-in native beats at 1 ms
per pixel. This loses the three correct DJ joint passes as well
as nine disputed assignments and three meters on failing grids.
It preserves timing errors too. There is no new musical acceptance.

The deck tests exercised the native provider, mixed SYNC in both
directions, preservation of a nonempty import, and the original
import-only paths. SYNC uses beat alignment when either side lacks
meter. Quantize retained the expected 500 ms Loop In and Hot Cue.
Beat Jump moved forward by 500 ms from the current position. This
is a host fixture, separate from the full-song delivery replay.

The RISC-V build check exposed an unused field without telemetry.
Companion 3a83fd0b902c3cd8b79d320c05e6ad3e0540814f limits that
pipeline field to the read probe. Target Clippy passed with warnings
denied for final, beat-only and beat-only with read probe. The host
deck suite passed 234 tests with one manual timing benchmark ignored.
No IDF package, COM3 operation, live display or audio test.

## Reproduction

Harness 5d47eed7fddbdc7cf152687b9c8585101b9eb991. S431 WSL environment,
empty private directory. Paired capture including builds 109.68 s
at 282996 KiB peak RSS. All 279 Python tests passed.

```sh
timeout 1800 python "$tools/apta_s432_beats.py" "$base" "$outputs"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

| Private artifact | SHA-256 |
|---|---|
| Default | 6f45a36bf8dddd24661d95d0a6afe5f220dee9f9152d1af799a075a043c6028f |
| Beat only | e18f5b2843ff768331b16868b858c24ac28450da794cae4c1ac4109f3e3ba52a |
| Report | f826c8000232b028197ba0304dd0700a4d2543c3dd4ebba5f5552416745e9560 |
