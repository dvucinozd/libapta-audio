# S395 preselection tempo coverage

Read-only diagnostic at parent 601e150. Use the 32 and 26 originals
in S394, excluding the 20 derivatives. Replay S390 and S394 grade
identities before analysis. No detector, label, selection or publication
changes. Both sets have prior exposure and were selected for rates
within the search bands. This measures a reference-assisted upper bound
on those sets only. No training, hardware or fresh holdout.

Before the S387 three-vote rule take the median of the four winning
quarter rates. Form only its two possible outputs with the original
centi-BPM rounding, never the entire search grid. Check linear and
Lanczos independently. Use S386 grade at 1% on stable charts, counting
unsupported references separately. Report matched pairs, stable
unmatched partners, all S341 outputs and the missing-only opportunity.
Separate unavailable median, wrong level, insufficient rate agreement,
insufficient contrast consensus and S390 veto. Check individual quarter
coverage to identify losses from aggregation. No threshold fitting.
One worker, 3 GiB VM, 1800 s stage limit. Stop on integrity failure.
Keep per-track data private.

## Result at 268fec121ec0a8881e48680810c7f914c2c6906e

| Cohort | Total | Stable | Linear candidate hit | Lanczos candidate hit |
|---|---:|---:|---:|---:|
| S387 originals | 32 | 30 | 30 | 29 |
| S390 transfer originals | 26 | 24 | 24 | 24 |
| Combined | 58 | 54 | 54 | 53 |
| Matched pairs only | 50 | 50 | 50 | 49 |
| S341 missing only | 46 | 42 | 42 | 41 |

The final two rows are overlapping subsets. Four variable charts were
ungradable. Their stable partners count in the combined result. All
12 S341 deliveries (9 correct, 1 double, 2 other) were left untouched.
Candidate coverage describes the separate S387 search even for those
12 tracks. It does not expose internal S341 candidates.

Linear had 27 slow and 27 fast hits. On 53 tracks every quarter found
the reference level among its two options. The remaining track had two
such quarters and a correct median pair. The largest relative error of
the closer median option was 0.407%. Descriptively 52/54 were within
0.1%. Lanczos lost one median hit despite one successful quarter.

### Decisions on the 42 stable S341 abstentions

| Linear S387 outcome | Slow reference | Fast reference | Total |
|---|---:|---:|---:|
| Correct | 10 | 10 | 20 |
| Half | 0 | 5 | 5 |
| Double | 1 | 0 | 1 |
| Fewer than three rates near the median | 1 | 0 | 1 |
| Rates agree but contrast votes do not suffice | 4 | 11 | 15 |
| Missing base | 0 | 0 | 0 |

S390 withheld one of the five half rates and retained all 20 correct
estimates. On the same subset Lanczos S387 had 18 correct, four half,
one double, 18 insufficient contrast votes and one missing base. Its
S390 veto withheld one half rate. Four variable charts remain outside
these counts regardless of any proposal. Original grades still apply.

The observed bottleneck in these selected bands is choosing the level
or abstaining. A correct candidate in hindsight does not establish a
safe selection rule. Before broadening use, measure false proposals on
stable songs outside 80–95 and 160–190 BPM. The narrow search always
returns a pair and could be inappropriate there. Preserve S341.

## Reproduction

Use the S394 environment with the pinned S390 and S394 captures, grades
and original packages. No re-decoding. Both score replays matched.
164 tests passed. Audit 3.30 s (59064 KiB peak RSS), repeat 2.40 s
(58860 KiB). Byte-identical private results SHA-256
`2841f8a382c3025fa610a0411bedbbb7298e74363b54d7d2465f2e481c65ba0b`.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s395_coverage.py" "$base" scores.json
timeout 1800 python "$tools/apta_s395_coverage.py" "$base" repeat.json
cmp scores.json repeat.json
```
