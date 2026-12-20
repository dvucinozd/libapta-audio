# S455 · Reference peaks before and after tempo weighting

[Plan](S455-PLAN.md) · [Results](S455-RESULTS.json) · [S454](S454-PULSE.md)

**Investigate preserving raw peak locations.** Among 16 supported 3/4
misses, 13 have a raw local maximum in the reference window. Seven retain
a weighted maximum on the same raw lobe outside the window. Six have no
weighted maximum on that lobe. Only three already lack a raw peak.
The pattern occurs in both sources (5/7 Ballroom and 8/9 GTZAN).
Only 4/16 have a matching global raw winner, all in GTZAN. Keep the
[S452 rejection](S452-PRIOR.md) of global prior removal in force.

| Supported clips | 3/4 | 4/4 |
| --- | ---: | ---: |
| Reference peak in both | 10 | 427 |
| Weighted only | 0 | 3 |
| Raw only, consistent with displacement | 7 | 31 |
| Raw only, local suppression | 6 | 60 |
| Neither | 3 | 16 |
| Total | 26 | 537 |

Of the 107 weighted 4/4 misses, 91 have a raw reference peak. Three
previously covered 4/4 clips require a weighted peak, so replacing the
entire peak set would lose coverage. These are all S454-supported clips,
including covered controls. Excluded 25 unknown meters and 24 triple
and 128 quadruple clips failing one or more S454 support checks.
Unlisted counters are zero. Raw-only is the sum of the two raw-only rows.

Coverage means any S453 local peak whose continuous ±2.5% search window
contains the annotated median tempo. Raw and weighted here refer to the
same normalized onset correlation before and after the 125 BPM prior.
The lobe test describes geometry only. It cannot identify which musical
pulse a peak represents. No new BPM, beatgrid or meter was delivered.
No independent transfer, whole-song or board test. Keep S341 unchanged.

## Reproduction

Frozen source 6789c3167bc6a37f84749ce62f48749e6c4b9ce5. Use the private
S454 WSL environment (Python 3.12.3) and S452 probe in a new private
directory. Capture checks the executable SHA-256, PCM, S341 stdout,
S451 trace and S452 winners. Scoring checks S453 peaks and the S454
report. All 740 clips passed. The probe and reference digests are
pinned in the scripts.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
timeout 1800 python "$tools/apta_s455_capture.py" "$base"
digest=9c3a4997113c7c55c32dc18c077027538b9781be575de512e8712b4401f55837
for i in score repeat; do
  timeout 1800 python "$tools/apta_s455_score.py" "$base" "$digest" "$i.json"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Capture 51.74 s, peak 69872 KiB. Scoring 0.87 and 0.80 s, maximum
50868 KiB. Identical reports, SHA-256
`23087d07293c8df38d4c801457562d4f298805d88e0f61594d598598133f23ad`.
All 311 tests passed.

## S456 proposal

Keep the original S341 winner. Before grading, take local maxima from
the raw vector and rank those locations by the existing weighted scores.
Measure the ceiling with at most two additional distinct windows, using
the same budget as S453. Compare paired gains and losses against S453
on the same supported clips, including 4/4 and covered controls. Track
how many of the 13 raw-only triple hits survive the budget. This is
a shortlist test, with no automatic switching or production changes.
