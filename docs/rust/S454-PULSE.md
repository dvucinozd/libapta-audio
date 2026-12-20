# S454 · Reference timing and pulse multiples

[Plan](S454-PLAN.md) · [Results](S454-RESULTS.json) · [S453](S453-PEAKS.md)

**Keep S341 unchanged.** A fixed bar or octave correction has no support
from the winning peaks in the 16 eligible triple-meter misses. Twelve
winners hit none of the tested rates. Two hit 3/2 of the annotated
tempo, one hit 2/3 and one hit 4/3. No winner hit bar rate (1/3),
half or double. Those three rates were representable on only 8, 15
and 9 of the 16 clips respectively. Presence of a weaker peak at a
multiple does not establish that the tracker follows that pulse.

## Reference checks

All 740 archived S350 grades reproduced for median BPM, completeness,
steadiness and annotated numerator. Exclude 25 unknown meters. Of 50
triple and 665 quadruple clips, the table covers only the 35 and 180
without any weighted local peak in the S453 window. Rows overlap.

| Check on misses | 3/4 | 4/4 |
| --- | ---: | ---: |
| Complete beat annotations | 35 | 180 |
| Consistent downbeat spacing and denominator | 35 | 180 |
| Reference window reachable by integer lag | 35 | 178 |
| All quarter medians stable | 30 | 151 |
| At least 80% of intervals within 3% of median | 16 | 111 |
| All checks passed | 16 | 107 |
| Any global peak near any quarter median tempo | 3 | 30 |

Internal consistency cannot confirm musical correctness. S350 GTZAN
numerators can themselves derive from downbeat spacing. The local check
compares global peaks with local tempo labels. It does not recompute
local spectra. Nineteen triple clips fail interval steadiness and stay
outside the pulse analysis. Variation alone leaves 16 steady misses.

## Controls

The 16 supported triple misses comprise seven Ballroom and nine GTZAN
clips. Across all local peaks, five include bar rate, four half and one
double, with potential overlap. Among 107 supported 4/4 misses, 20
winners hit half, nine double and 51 none of the tested ratios.

Nine pairs met the source and tempo criteria. Eight triple winners
and four matched quadruple winners hit no tested ratio. Seven triples
remain unmatched. There is only one supported Ballroom quadruple miss.
The small matched set cannot establish a genre or meter effect. Counts
for all peaks and representable rates may overlap. Omitted keys mean zero.

## Reproduction

Source bfdb1a920207b17b904138f64ac26edc8a78e740. The scorer pins S350
truth and grade inputs and the private S453 peak archive by SHA-256,
and checks ordered PCM identities. S350 score350.py reference
`893f6ebad210c3d279d696b076b900a1fc2c4a0b1868a65f94912a74bdf2c2c9`.
Use the S453 WSL environment (Python 3.12.3) in a new private folder.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in score repeat; do
  timeout 1800 python "$tools/apta_s454_pulse.py" "$base" "$i.json"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Identical aggregates in 0.94 and 0.82 s, maximum 42596 KiB RSS.
SHA-256 `0f6a31acbfab4a674af56afda07e2d431b9c3c582db9ae7c8964b976fbdf018a`.
All 308 tests passed. Exposed host audit only. No detector change,
independent transfer, release or P4 evidence.

## S455 proposal

Check whether the reference peak exists before weighting on the 16
steady triple misses and supported quadruple controls. S452 stored only
the two winners. Reuse its exact paired Rust instrumentation and retain
all raw lags privately. Compare local peak presence before and after the
prior, including previously covered steady clips as controls. Separate
missing raw peaks from peaks shifted or suppressed by weighting. Keep
global prior removal closed. If the peak is already absent upstream,
focus subsequent work on the onset signal instead of lag selection.
