# S401 unsmoothed local tempo evidence

Parent e49b831. Host-only diagnostic on exposed data. Select the 14
S400 rows with a timing audit by sorted unique PCM hash. No status,
reference or timing enters the detector. Replay S398 probe bytes and
S399 decisions. Only a veto is allowed on the eleven new proposals.
Shadow flags on three abstentions use the first S398 candidate. Leave
other abstentions and all S341 outputs unchanged.

Test whether the smoothed path hides sustained loss of the proposed
clock. Use S380 Rust envelopes, normalization and peak spacing. For
all window lengths keep only lags 1 and 2 (relative weights 40 and 25,
renormalized) so 40 BPM still leaves one second overlap in four seconds.
Use S374 40–300 BPM lattice, prior and S380 raw peak floor 0.10. One
second hop, full windows only, no path. Primary length 6 s. Compare
4 and 12 s as diagnostics only. A window is contrary when it has peaks
but none of its three peaks supports the proposal, half or double
within 3%. Empty windows break runs. Require five consecutive contrary
centers anywhere. This is loss of support, not a decoded new tempo.

Freeze outputs before scoring. For timing only, compare each explicit
chart rate against the rate with longest cumulative duration (earlier
wins ties). Identify changed spans beyond 1% and test whether a flagged
run includes a center there. Separately report top-three matches to the
instantaneous chart rate at 1%. Primary screen requires vetoing the
unknown S399 addition with overlapping evidence while preserving all ten
correct additions. Report all four maps, unsupported times and false
flags separately. Reject on regression without tuning. No training,
hardware, relabeling or fresh acceptance claim. Keep raw data private.
One worker, 3 GiB VM, 90 s child and 1800 s stage. Preserve failed
artifacts and retry integrity errors only.

Private cohort SHA-256
`804d44cabcf971b0bbdd2fb537b99bfa50a6545a1ef1105c3277bce1fa719a6d`.

## Result at d1ef031aa55b76250f32f07871a116ec8850f2e5

Reject the primary six-second rule. It withheld the unsupported
proposal during the slower ending but also lost three correct chart
additions and one correct DAT addition. Preserve S341 and prior grades.

| Window | Correct retained | Unknown withheld | Variable maps with aligned flag | Other variable maps flagged off target |
|---|---:|---:|---:|---:|
| 4 s comparison | 7/10 | 1/1 | 1/4 | 1 |
| 6 s primary | 6/10 | 1/1 | 1/4 | 1 |
| 12 s comparison | 10/10 | 1/1 | 1/4 | 0 |

The other three variable maps already had no S399 output. No window
length flagged a run overlapping any of their changed sections. The
four- and six-second rules flagged one of those maps elsewhere.

| Window | Slower ending, flagged / changed centers | Local reference among three peaks | Other maps, local hits / changed centers | Uncovered centers across four maps |
|---|---:|---:|---:|---:|
| 4 s | 10/18 | 1/18 | 3/23 | 6 |
| 6 s | 13/17 | 1/17 | 2/22 | 4 |
| 12 s | 9/14 | 0/14 | 1/19 | 0 |

Overlapping centers are correlated. The 12 s comparison detected a
loss of support for the proposed clock, without recovering the local
reference rate. Its longest contrary run on any correct addition was
one center versus nine on the unsupported addition. Unlike S400 the
comparison also changes hop, harmonic weights, tolerance and the veto
criterion. No single change can be credited from this comparison.
Treat the 12 s result as a lead only. Freeze that configuration before
testing other artists, including slowdowns, steady controls and quiet
breaks. Do not select or tune it on this cohort again.

## Reproduction

S398 environment, private empty directory. To reconstruct cohort.json
zip the flattened S398 capture with flattened S400 scores in order.
Keep the PCM hash of each row with a status field in the score and
write the sorted list using Python json.dumps with no trailing newline.
Only the subset used new audio processing. All 163 prior decisions
and S400 scores replayed. The probe matched S341 on all 14 inputs.
177 Python tests passed. Repeated capture and scoring were byte-identical.
An independent run-length calculation reproduced all flags.
Capture 29.84 s (125696 KiB peak RSS), scoring 4.63 s (69984 KiB).

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s401_local.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s401_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | bfb7615ecf5f71abf8a5c6bc2c35af2d7a878feefc3c7caa3c76c51fca105ddd |
| Scores | ca61b35e1089b5391b25b3996ba23080e24aeed8d7e955a570059183412acbd9 |
