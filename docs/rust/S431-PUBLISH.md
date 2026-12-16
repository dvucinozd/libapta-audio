# S431 conservative native meter publication

Parent b1b81f164a1a2178b0e6edf1cad0fcbc39820cdf. Host-only Rust
candidate on already exposed development inputs. S341 stays fixed.
No training, fresh holdout, imported-grid edits, firmware or device.

For an existing meter split the original strength array by beat
index into four contiguous quarters using floor boundaries. Reapply
meter_phase for 3 and 4 to each slice with the original 0.09 score
and 0.045 margin. Count only the same winning numerator and original
ordinal after translating the slice origin. Require three or four
votes. Never add, rotate or change a meter. Otherwise publish
unknown beat phase and no meter. Preserve BPM and all beat times
and rates. No extra PCM, FFT or frequency search.

Replay every metered S429 output and every metered S350 clip on
the staged probe. Unmetered paths bypass unchanged. Include the
two full S341 synthetic 120 BPM controls (4/4 and 24-bit 3/4).
Freeze before scoring. Require byte parity on retention and exact
beat and tempo parity on suppression. Compare with keeping all
S341 meters and withholding all. Use S430 passing-grid controls
and disputes separately per set, failing grids separately. Use
locked S350 joint grades, reporting reference three separately.
Require both synthetic outputs intact and no lost joint success
anywhere. Require at least one aligned dispute suppressed on each
full-song set. Failure ends this candidate without tuning or port.
Passing only permits transfer testing. One worker, 3 GiB VM, 300 s
build, 90 s children and 1800 s stages. Preserve failures, stop on
integrity errors, retry repairs only. Keep source records private.

## Result — reject, retain S341

The staged Rust policy preserved final BPM, beat count, timestamps
and per-beat BPM for 36618 beats on 237 metered inputs. Retained
outputs matched S341 byte for byte. Withheld outputs had meter zero
and unknown phase on every beat. Only metered inputs were rerun.
Unmetered outputs are unchanged by construction. The original
S430 results and S429 grades replayed exactly.

On passing grids, counts below give reference matches / disputes
still published. The last column is the cost of the candidate.

| Set | Keep S341 | Three votes | Withhold all | Matches lost / disputes removed |
|---|---:|---:|---:|---:|
| DJ | 3 / 9 | 2 / 7 | 0 / 0 | 1 / 2 |
| S356 DAT | 8 / 9 | 6 / 6 | 0 / 0 | 2 / 3 |

Withholding all removes correct bars too. The candidate kept
8/11 correct and 13/18 disputed assignments on aligned grids.
Of the six meters on failing grids it kept all three DJ and two
DAT outputs. Including those failures, joint passes per published
meter went from 3/15 to 2/12 on DJ and 8/20 to 6/14 on DAT.
Absolute joint coverage fell in both collections.

Post-score vote breakdown for aligned outputs:

| Group | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| DJ match | 0 | 0 | 1 | 1 | 1 |
| DJ dispute | 0 | 1 | 1 | 1 | 6 |
| DAT match | 0 | 0 | 2 | 4 | 2 |
| DAT dispute | 0 | 1 | 2 | 4 | 2 |

Six of nine disputed DJ assignments persisted unanimously. The
same broadband accent can recur at the wrong ordinal throughout
a track. Agreement is not calibrated confidence. Do not tune the
vote threshold, rotate bars or promote this candidate.

### Transfer and triple-meter controls

Both ten-minute 120 BPM click tracks (S296 4/4 and S301 24-bit
3/4) retained all 1200 beats each and original numbering with four
votes. On the 200 metered S350 clips only 21/47 locked joint passes
survived. The rule also withheld 63/153 nonpasses. These include
other failures and cannot all be counted as corrected bar errors.

| Clip group | Joint kept / lost | Nonpass kept / withheld |
|---|---:|---:|
| new | 11 / 8 | 42 / 24 |
| last | 5 / 9 | 20 / 19 |
| prior | 2 / 3 | 13 / 7 |
| old | 3 / 6 | 15 / 13 |

Of 50 clips with a three-beat reference, S341 emitted a meter on
four. All four received two votes and lost numbering, including the
only joint pass. The other 46 had no meter to gate. Synthetic
success does not establish musical 3/4 reliability.

Next separate product display policy from musical inference. Evaluate
a reversible host-only option to display native beat lines without
bar claims while retaining imported bar markings. Check engine
phase jumps, sync and quantize separately from visible annotations.
Report the cost of withholding known-good native numbering, including
triple-meter cases. No production default change or P4 qualification.

## Reproduction

Capture 2227105365ffb81b6f66c10958c3ceeb7efce8e8 and scoring
99485dd9ceebed5bfa055f4ac39f9831db8ff6c2. S430 WSL environment,
empty private directory. Capture including release build took
83.16 s at 326380 KiB peak RSS. First grade 6.87 s at 59732 KiB.
Two grades were byte-identical. All 277 Python tests passed.
Two additional temporary Rust fixture tests using the staged policy
and extracted meter_phase passed for shifted slice origins, silence
and cancellation. No physical timing or memory claims.

```sh
timeout 1800 python "$tools/apta_s431_capture.py" "$base" "$outputs" > log
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
for out in score check; do
    timeout 1800 python "$tools/apta_s431_score.py" "$base" "$(tail -1 log)" "$HOME/apta-dev/dj-final/frozen-labels.csv" "$outputs" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Probe | 85e271b32b09329caa794b30acdd9bbabdc089468923f8b96c737cd83727d5cf |
| Capture | 8604494f231ac822c272462167449d91ccb2a381b9ea5281abe9e58ff6e79a7f |
| Score | cf1c536edd407cc9f6aec60dc8307013ebe82df873a288e69964bf46951863ac |
