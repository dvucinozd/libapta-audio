# S430 bar rotation and meter-free delivery audit

Parent bbd64043170fef73734cd796d143d7324bf63753. Use the exposed
S429 population and unchanged grades. For every passing grid with
meter (12 DJ, 17 S356) freeze timestamps for each of the four
possible first-beat ordinals. Score the full song and each time
quarter separately at inclusive 70 ms. Require a unique same winner
on all five comparisons with F1 >=0.80 whole and >=0.70 each quarter.
Check DJ winner against the direct anchor within 0.10 beat. Report
controls and disputes separately. Count controls broken by rotation.
Reference-assisted upper bounds only. No detector, automatic shift,
reserved data, training, relabeling, firmware or board operation.

In a temporary S341 host harness call the pinned legacy Delivery
constructor twice on each successful DJ result, removing only the
optional meter on the second call. Check identical BPM, count,
timestamps and per-beat tempo on both banks, geometry, absent meter,
unknown ordinal and beat-only lines using the extracted UI grid
method at 1 ms per pixel. Replay S429 unmodified stdout for all 59.
Audit engine and UI wiring separately. No physical display claim.
Freeze outputs before opening labels. One worker, 3 GiB VM, build
300 s, children 90 s, stages 1800 s. Preserve failures, stop on
integrity errors, retry repairs only. Keep individual traces private.

The initial grading attempt at 47b37b5 stopped before rotation
scoring. S429 tempo band keys are integers in memory and strings
in JSON. Only that section differed in memory. The serialized
report matched byte for byte. Compare the original serialized
form and rerun with the same frozen banks and scoring rules.

## Result — stable within songs, no common correction

The original S429 report replayed byte for byte. Columns below
count the unique winning original zero-based phase to mark as
beat one. Phase 3 means the preceding beat modulo four.

| Passing grid with meter | Unchanged | Next beat | Two beats | Previous beat | Minimum winning quarter F1 |
|---|---:|---:|---:|---:|---:|
| DJ controls | 3 | 0 | 0 | 0 | 1.000 |
| DJ disputes | 0 | 2 | 3 | 4 | 1.000 |
| S356 controls | 8 | 0 | 0 | 0 | 0.986 |
| S356 disputes | 0 | 2 | 1 | 6 | 0.980 |

All 29 whole-song winners agreed across the four quarters and
cleared the registered gates. All 12 DJ winners matched the direct
anchor. Projection from that same anchor is not independent
corroboration. S356 uses actual DAT events with the reference
limitations described in S366. No alternative rotation passed
whole-song bar F1 on any control. A universal one-beat move back
would recover four DJ disputes but lose all three DJ controls,
and recover six S356 disputes but lose all eight S356 controls.
No reference-assisted choice is deployable. Three other meter
outputs per set had failing grids and remain outside this test.

## Legacy host behavior

Ruzina APTA 05927a0c508ae174faeec6fb0b4ef05b589a0e6b, legacy
JC1060 rust-core. Original stdout matched on 59 DJ WAVs. The
paired Delivery::new calls covered 50 grids plus four tempo-only
results. Five abstentions produced no delivery. Engine and screen
banks kept all 41670 beat timestamps and rates. In the 15 metered
grids, 12841 beat ordinals became UNKNOWN_BEAT_PHASE (65535).
The extracted Wave::grid method returned ordinary beat lines for
all masked beats, including the former 3213 bar lines. The test
uses synthetic color IDs, no shading and one pixel per ms.

Code inspection of src/deck_engine.rs around line 618 shows the
eligible stopped-deck commit sets base BPM from screen.bpm and
keeps an imported grid when present. src/slint_ui.rs around lines
2087 and 3421 clears the dedicated meter text on None and takes
the committed beats independently. The BPM goes through deck
state. The host test does not exercise live mailbox scheduling,
actual pixels, physical PLAY, synchronization on hardware or COM3.
The deck phase-jump test passed for either side lacking meter.
The initial deck-engine feature alone omitted IDF symbols required
by the test module. The correct idf-deck-engine feature passed.

Keep S341 unchanged. Next test a conservative publication policy
in a host-only comparison: withhold native bar numbering when
uncertain, preserve tempo, beat times and imported data. Compare
against both always publishing and always withholding on these
controls. Account explicitly for the cost of suppressing correct
bars. Include separate known 3/4 controls before any product change.

## Reproduction

Capture 1c51cb42e348955d85db351c7e98ff6302f50adb and grading
e90d2e24501601bda6226140bf721113eb1c1f05. S429 WSL environment,
Cargo 1.95.0 and empty private directory. Capture including build
67.73 s at 277748 KiB peak RSS. First successful grade 7.35 s at
58912 KiB. Both scores identical. All 274 Python tests passed.

```sh
timeout 1800 python "$tools/apta_s430_capture.py" "$base" "$audio" > log
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
for out in score check; do
    timeout 1800 python "$tools/apta_s430_score.py" "$base" "$(tail -1 log)" "$HOME/apta-dev/dj-final/frozen-labels.csv" "$out.json"
done
cmp score.json check.json
CARGO_TARGET_DIR="$PWD/deck-target" cargo test --offline --locked --manifest-path "$core/Cargo.toml" -j1 --lib --features idf-deck-engine phase_jump_uses_the_nearest_beat_if_either_grid_has_unknown_meter
```

| Private artifact | SHA-256 |
|---|---|
| Probe | 49825be9efc67ee2987645c05ad655dc12eeaf8639a5b4747f51c7482e167d3e |
| Banks | 6ee1730374fa6d85d05f8484d4b03940ca04e0cf8e0a41b72d1d41c9b6993971 |
| Score | 3022c2a3f33889961327c1ff69b067989e406fc4aef20f54acb3d2c90e4a3e91 |
