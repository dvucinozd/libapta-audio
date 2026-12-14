# S396 narrow search on S386

Parent 29ce345. Host audit of all 44 pinned S386 originals, already
exposed development data. Test whether the S387 contrast vote and S390
joint check abstain outside 80–95 and 160–190 BPM. Use the original
linear interpolation. Freeze PCM-only outputs before chart access,
reproduce S386 capture fields and grades, keep every S341 delivery.
No model, native changes, training or holdout. One worker, 3 GiB VM,
90 seconds per child and 1800 seconds per stage. Preserve failed runs,
retry integrity faults only. No tuning. Keep individual data private.

Group by first stable S386 chart rate, endpoints inclusive with 1e-6
BPM allowance for decimal encoding only. Separate outside tracks still
reachable within S386 1% grading tolerance from unreachable rates.
Keep variable maps unknown. Report S395 two-option coverage, S387 and
S390 raw proposals and actual additions on S341 abstentions. Report
correct, half, double, other, unknown and absent separately. A proposal
is false only if graded wrong. Insufficient denominator is inconclusive.
Any wrong or unsupported addition rejects standalone use. Even a clean
audit is insufficient for promotion.

## Result — reject both as unrestricted fallbacks

| S386 population | Tracks | S387 proposals | S390 proposals |
|---|---:|---|---|
| Outside, before bypass | 13 | 11 wrong | 8 wrong |
| Outside, missing only | 2 | 2 wrong | 2 wrong |
| Inside, missing only | 26 | 17 correct, 2 half | 15 correct, 2 half |
| Variable, missing only | 4 | 3 unknown | 2 unknown |

Unlisted proposals were absent. No edge cases. S341 supplied 11 correct
outside results and one other error inside. These 12 were untouched.
The inside raw counts equal the inside additions. Both candidate pairs
and decisions were evaluated without revealing the group to the detector.
The linear median pair covered all 27 inside rates and none outside.
Of 32 missing, S387 proposed 17 correct, four wrong, three ungradable
and withheld eight. S390 proposed 15 correct, four wrong, two ungradable
and withheld 11. No grid or meter changes.

Exploratory breakdown using 1% relative error around 2/3 and 4/3 of
the chart rate found 3 and 6 raw outside proposals respectively for
S387, 2 and 5 for S390. Only two outside songs needed a fallback.
See [S397](S397-FULL-BANDS.md) for a larger missing-only check.

## Reproduction

Capture c4ba1b507d5f304ca4258c179700c70fdc4e6b9a (162.49 s, 275200 KiB
peak RSS). Scoring at 900697c retained the same S396 code (4.20 s,
55064 KiB). All S386 fields and grades replayed exactly. Repeat scoring
was byte-identical. 166 Python tests passed before capture.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s396_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s396_score.py" "$base/s386-20261214" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 0645bbe2edd0dd2b3cbb34871f67a373783ae1ff5c53787a05cf666656431e9e |
| Scores | cf74c8c2c846c05b8706e62623f68cf281efa3371dd7c1cc7d6ae796c1a80cf4 |
