# S453 · Three weighted peaks miss most triple-meter references

[Plan](S453-PLAN.md) · [Results](S453-RESULTS.json) · [S452](S452-PRIOR.md)

**Stop this shortlist.** Ranks two and three recover 3/46 initial misses
(required 24) and 1/37 S452 double misses (required 19). Every initial
hit was retained by construction. Even allowing every positive local peak
before separation covers only 15/50 triple clips. The remaining 35 have
no such peak within the registered window. A strong individual lag in
[S451](S451-GRID.md) can be on the slope of a peak.

| Group | Graded | First | Added second | Added third | Covered | All local peaks | Double misses recovered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3/4 clips | 50 | 4 | 2 | 1 | 7 | 15 | 1/37 |
| 4/4 clips | 665 | 356 | 48 | 35 | 439 | 485 | 56/215 |
| 3/4 drum renders | 4 | 2 | 0 | 1 | 3 | 4 | 1/2 |
| 4/4 drum renders | 11 | 8 | 2 | 1 | 11 | 11 | 1/1 |

Three distinct windows existed for 30/50 and 556/665 clips respectively
and all 15 aligned renders. Every graded row had at least one candidate.
Excluded 25 unknown meters and one unsupported drum alignment. Missing
counter keys mean zero. The 83 extra 4/4 clip hits assume perfect selection.
These counts measure initial ±2.5% search coverage only. No BPM or grid
was replaced. No whole-song extension, transfer test or hardware trial.
Keep S341, the tempo prior and native beat-only delivery.

## Reproduction

Frozen source b7645dd88f5fed8729fe1643a3b9898995d22dfe. Use the private
S452 WSL environment with its caps, labels, tools and base directories.
Run from an empty private folder. The S452 whole-song report is replayed
only as an integrity check. No whole-song shortlist was scored.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ln -s "$base/s446-20261219/capture.json" capture.json
for i in a b; do
  timeout 1800 python "$tools/apta_s453_peaks.py" "$base" "$i.json"
done
cmp a.json b.json
digest=dd82f52202f6fbb94c9678df9b7be86b9395bd93cdf17b64dce38fec4d185e79
for i in score repeat; do
  timeout 1800 python "$tools/apta_s453_peaks.py" "$base" "$i.json" "$labels" a.json "$digest"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Python 3.12.3. Identical captures took 1.22 and 1.00 s (peak 52816 KiB).
Identical reports took 7.75 and 8.99 s (peak 81860 KiB), SHA-256
`541fac0b877393cbf560c5af198c06067753163b782a96cb1d1d9817b7b4bd86`.
All 305 tests passed.

## S454 proposal

Audit the 35 triple clips missing every local peak. Check annotated beat
intervals, meter consistency, local tempo variation and search range first.
For steady supported references, measure whether peaks align with whole
bars, subdivisions or other beat multiples. Compare matched 4/4 controls.
Keep this diagnostic separate from a tempo correction. Do not expand
the shortlist or tune against the labels.
