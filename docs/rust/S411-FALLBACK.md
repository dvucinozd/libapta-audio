# S411 centered tempo-only fallback

Parent 2b87c1a. Host development only on all 197 S410 inputs. Test
whether a single centered retry after native abstention increases
usable BPM coverage while preserving every S341 delivery. All inputs
previously exposed. No new training, tuning, holdout or firmware.

Run the frozen S341 control first on verified identical PCM. Require
exact archived stdout. Bypass every existing result byte for byte,
including grids, meters and disputed rates. Only on native abstention
run the private staged S405 Rust harness once with the S410 centered
and prior-weighted winning lag. Compute the f32 mixed-channel mean
before correlation and reconstruct the original sum before windowing.
Keep all native lag, search, phase, harmonic, grid construction and
quarter checks. Suppress any new grid and meter at the result boundary.
Use native final centi-BPM, not the first frequency estimate. Require
S410 centered winner, score and first frequency parity on retries.
No reference, cohort, rank oracle or metadata routing.

Freeze before paired scoring with S410 clocks. Report all 82 stable
and 16 unsupported abstentions. Preserve the 94 S406 controls and five
S408 deliveries. Require at least one correct new BPM within 1% and
zero wrong or unsupported additions. Reject on any failure without
retuning. Separate first-frequency matches from final deliveries.
No grid or meter credit. Independent transfer and P4 budgets remain
open even on a clean screen. One CPU worker, 3 GiB VM, 300 s build,
90 s children and 1800 s stage. Preserve failed artifacts, retry only
integrity repairs. Keep media and individual results private.

## Result — reject

All 197 unique PCM inputs reproduced the archived native bytes. All
99 existing deliveries bypassed the retry unchanged, including the
disputed outputs. No retry emitted beats or meter. Two independent
scoring runs on the frozen capture produced identical bytes.

| Retry group | Inputs | Within 1% | Half | Double | Unverified BPM | Absent |
|---|---:|---:|---:|---:|---:|---:|
| Stable chart | 82 | 22 | 8 | 2 | 0 | 50 |
| Unsupported | 16 | 0 | 0 | 0 | 2 | 14 |

Of the 25 first-frequency matches, 22 reached delivery. Two stopped
at quarter energy and one at quarter edge. Of the 57 other estimates,
47 stopped and ten retained their initial factor-of-two disagreement.
Even the resolved phase path delivered five half and two double rates
alongside 20 matches. The two unsupported additions have a variable
chart and insufficient coverage respectively. Both count against
acceptance. Agreement among scoreable additions was 22/32 (68.75%).

Keep S341. The quarter checks suppressed all 44 non-octave misses
but allowed ten octave disagreements. A stable phase alone cannot
establish the intended beat level. Before designing another selector,
cross-check all 34 additions on identical PCM with the frozen S379
dual-model protocol, including matching controls. Report support for
each clock and inconclusive cases separately. Preserve chart scores
and treat model votes as corroboration only. No threshold tuning.

## Reproduction

Host harness fa14b07eacfbce946f6f5deaab003b10461271d8 with ruzina-apta
05927a0c508ae174faeec6fb0b4ef05b589a0e6b. Use the S410 WSL environment
and an empty private working directory. Synthetic silence abstained
and a 120 BPM click returned only 120.00 BPM. All 202 tests passed.
Build and capture took 370.93 s at 294620 KiB peak RSS. First scoring
took 9.41 s at 104300 KiB. No firmware changes or P4 timing claims.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s411_capture.py" "$base" capture.json > log
for out in scores.json check.json; do
    timeout 1800 python "$tools/apta_s411_score.py" "$base" capture.json "$(tail -1 log)" "$out"
done
cmp scores.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | b1d041dfcd5f57ddd89abb8723450ae6e1ba1bfdf2d6eb3ffaa179f17d7f8f4f |
| Scores | cd04720bf18d75928769f6d915abf3a51cfb6c2308587595040221dc482d3bad |
