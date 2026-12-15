# S419 local bass and upper attack timing

Parent dcd319851183b6e2bed7ec4b44c1ce86d308842e. Host audit only.
S349 found precise subdivisions on correct slow grids. S388 tested
alternating band strength. Here test whether the relative delay
between bands repeats on the strong and intermediate pulses more
consistently on the four S417 corrections than on correct slow controls.
No new selector or threshold tuning. Keep S341 and all grades.

Use the S418 inputs and time windows, pinned S380 native flux at
512 source frames per hop, identical PCM and S341 stdout. Fit a local
doubled pulse by the phase of the first complex moment at 2B using
the sum of mean-normalized bands. Strong parity is the one with
greater average combined flux at the nearest hop. Ties keep even.
These are local proxies only, with no supplied beat phase.

Use complete adjacent pairs from the fitted phase, one pulse per
parity. Within each band take the strongest local maximum above the
window mean within 20% of the doubled period capped at 80 ms.
Use earliest on ties. Measure signed offsets from each pulse and
upper minus bass delay. A pair supports repetition if both bands
are present at both pulses and their relative delays differ by at
most two hops. Score per window by supported pairs / complete pairs.
Missing peaks count against support. Degenerate windows score zero.
Track score is the mean over all windows. Report coverage, timing
and separation without proposing a threshold.

Freeze before opening model votes and charts. Require all four S417
model fixes strictly above all chart matches at or below 100 BPM
in S417 and both S416 sets. Missing evidence is inconclusive. Report
S415 separately. No pooling of duplicate tracks. Stop this timing
direction on overlap. No training, holdout, hardware or promotion.
Exposed development only. Single worker, 3 GiB VM, 90 s children,
1800 s per stage. Stop on integrity failure, preserve attempts, retry
repairs only. Keep individual traces private.

## Result — reject and stop the timing approach

The four model-corrected S417 tracks overlapped every slow-control
group. Even the highest score among the four was below the highest
S417 slow control. No lower bound on this measure can recover any
of those four while preserving all three S417 slow matches. The
S415 discovery ranges also overlap. Do not tune a cutoff or invert
the rule. Keep S341 and previous grades unchanged.

| Group | Tracks | Windows | Complete peaks / pairs | Repeating pairs | Track score range | Median |
|---|---:|---:|---:|---:|---:|---:|
| S417 model fixes | 4 | 66 | 1027/1190 | 596 | 45.05–55.76% | 49.96% |
| S417 other half rates | 2 | 49 | 804/896 | 399 | 43.41–45.61% | 44.51% |
| S417 slow controls | 3 | 70 | 1106/1244 | 749 | 48.78–71.77% | 54.38% |
| S416 primary slow | 6 | 145 | 2148/2576 | 984 | 18.49–55.17% | 40.26% |
| S416 challenge slow | 21 | 367 | 5356/6538 | 2749 | 26.21–67.52% | 41.59% |
| S415 discovery fixes | 4 | 104 | 1668/1776 | 1123 | 53.67–76.42% | 59.58% |
| S415 discovery slow | 4 | 90 | 1535/1657 | 922 | 37.05–77.45% | 54.08% |

Track scores weight windows equally. The table highlights comparison
groups. All 83 track and starting-rate combinations were retained,
including six tracks shared between S416 sets. No empty windows.
Among peaks present in both bands, median upper minus bass delay
on S417 fixes was −10.67 ms on strong pulses and 0 ms on intermediate
pulses. Slow controls measured −10.67 ms on both. The difference is
one native hop. These are local flux peaks, not annotated drum events.

Next audit the impact on the actual S341 output population. Separate
wrong delivered rates from withheld rates and failed diagnostic retries.
Quantify where a change would benefit the native product before any
new estimator work. No inference rerun or target changes required.

## Reproduction

Host source e25f641b4e747d3fb26ad1d28b22e7735bdb5255. S418 WSL
environment and empty private directory. All 229 tests passed.
All 77 unique inputs matched PCM hashes and archived S341 stdout.
Capture took 134.23 s at 162200 KiB peak RSS and first scoring 3.61 s
at 99432 KiB. Two scoring runs were byte-identical. An independent
integer-hop delay calculation reproduced every group range and median.
This Python audit reads Rust envelopes. No firmware or P4 timing test.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s419_timing.py" "$base" "$work" </dev/null > log
for out in score check; do
    timeout 1800 python "$tools/apta_s419_score.py" "$base" "$(tail -1 log)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 17bef168e2381788582e824ac175cd30daae454d9a08f7101cd17a6886493ef6 |
| Scores | f64017e2ca267106a98bb91aa6c32ee49d2d432dc528b5b9d4bb9f82ca3809b5 |
