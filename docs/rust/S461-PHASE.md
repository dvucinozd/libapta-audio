# S461 · Local rate integration improves some phase comparisons

[Plan](S461-PLAN.md) · [Results](S461-RESULTS.json) · [S460](S460-LOCAL.md)

**Proceed to wider host validation only.** Integrating the local tempo
path recovered six supplied comparisons and lost one. All net gains
came from one recording. The other gained one and lost one. Neither
control lost a passing pair. This passes the diagnostic continuation
rule. Keep S341 and native beat-only delivery unchanged.

## Paired results

Counts within 50 ms compare the S460 endpoint midpoint estimate with
the integral on identical 12 s pairs. Median columns are absolute ms.

| Population | Pairs | Midpoint | Integral | Gains | Losses | Median before | Median after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Supplied | 86 | 44 | 49 | 6 | 1 | 45.598 | 42.158 |
| Clear endpoints | 38 | 19 | 23 | 4 | 0 | 48.295 | 41.352 |
| Either endpoint ambiguous | 48 | 25 | 26 | 2 | 1 | 45.598 | 42.531 |
| Strong at all five centres | 70 | 41 | 46 | 6 | 1 | 38.119 | 30.806 |
| DJ controls | 283 | 277 | 277 | 0 | 0 | 21.349 | 21.349 |

Of 146 possible supplied pairs, 58 lacked a supported endpoint. Two of
the remaining 88 had a missing internal rate. Excluding them explains
why the baseline denominator differs from S460. All 283 control pairs
were eligible. Clear and ambiguous partition the main row. Strong
throughout overlaps both. Adjacent midpoint and integral residuals
agreed on all 102 supported supplied and 289 control comparisons.

Among 16 supplied pairs with an interior weak phase but a complete rate
path, only 3 agreed within 50 ms using either method. Seven of the eight
integrated residuals near half a cycle occurred in this subset, compared
with one among 70 strong-throughout pairs. This is a descriptive contrast
derived from the planned subsets. Total near-half counts were unchanged
(eight supplied and six control). Neither this pattern nor a wrapped
residual proves an offbeat switch. Integer-cycle slips are invisible.

Windows are reused across comparisons. These are two exposed recordings
and two known positive controls. No reference labels entered scoring.
The result measures internal phase agreement. The S459 alignment and
matched controls remain unresolved. No grid, BPM, hardware, transfer
or release qualification.

## Reproduction

Frozen source b8e7a9dcf29761a49d68bae2d21261a675b0ea5c. Python 3.12.3
in the private S460 WSL environment. The scorer pins the original
capture and reproduces the S460 summary digest before comparing paths.
Use an empty private working directory.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in a b; do
  timeout 1800 python "$tools/apta_s461_phase.py" "$base/s460-20261220/first.json" "$i.json"
done
cmp a.json b.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Runs 0.98 and 0.87 s, maximum 43684 KiB RSS. Identical aggregate
SHA-256 `e9eddc30d3cadc3ac5c11c710f09a406408e36f4a7e7eb468f47f2eb48e3f40c`.
All 333 tests passed. Absent exclusion counters mean zero.

## S462 proposal

Replay the fixed S460 and S461 comparison on the remaining 57 in-range
S446 DJ recordings. Report per-track gains and losses, weak interior
versus strong-throughout strata and coverage, including abstentions.
Separate existing passing grids from other deliveries after capture.
Use the archived DJ clocks only for their supported scope. Do not treat
a projected single anchor as proof of local phase accuracy. Keep this
an exposed development check and avoid automatic flips or new output.
