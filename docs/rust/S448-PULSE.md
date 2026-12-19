# S448 · Full-song pulse disagreements, 2026-12-20

[Plan](S448-PLAN.md) · [Aggregate results](S448-RESULTS.json) · [S446](S446-AUDIT.md)

**Keep S341 and beat-only delivery.** Replayed the complete S446 grades
byte for byte. Of 178 exposed songs, 102 emitted grids. The same 88 pass
and 14 disagree despite matching tempo. No algorithm, threshold, grade,
device or production change. This is diagnostic evidence on previously
used recordings, with unknown model training overlap.

## Why these grids disagree

| Timing compared with original reference | DJ | S356 |
|---|---:|---:|
| Failed grids | 5 | 9 |
| Whole F1 below .80 | 5 | 8 |
| Quarter F1 below .70 in Q1 / Q2 / Q3 / Q4 | 5 / 5 / 5 / 5 | 8 / 7 / 8 / 8 |
| Midpoints pass and Q1 delay transfers, no drift flag | 4 | 2 |
| Midpoints pass with drift flag | 1 | 1 |
| Q1 delay transfers alone | 0 | 4 |
| Drift flag alone | 0 | 2 |

Last four rows partition the disagreements. A midpoint pass compares
successive S341 beat midpoints against the reference. Q1 delay transfer
means subtracting the first-quarter median signed residual clears .70
in each remaining quarter. The drift flag compares Q4 and Q1 medians
at fixed index offset, absolute difference above 70 ms. It avoids nearest
beat wrap but can include missing beats. Alignment uses the first estimate
and nearest available reference, omitting unmatched end events.

These are relative clock tests using a known reference. The offset is
unavailable at inference. The Q1 test also clears 86 of 88 passing grids.
One DJ pass has a drift flag, another clears none of these tests. A
blanket drift veto would lose a correct result. No causal claim follows
from the success of a reference-derived shift.

### DJ

All five miss the direct verified anchor at 0.10 beat. All five agree
with the projected clock at midpoints. The projected quarters come from
one anchor and constant period, so they cannot independently validate it.
S366 estimators were run on the identical verified PCM. At 70 ms F1
>= .80 overall and >= .70 in every quarter, only one of the five has
joint support, for S341. None have joint support for the midpoint or
projection. The first five passing controls have joint support for both
reference and grid on three. Two controls lack joint support.

Post-score breakdown (Beat This! / madmom) on the five disagreements:
one grid / grid, one midpoint / neither, one neither / grid, two neither /
neither. Neither denotes failure to clear all gates for any tested clock.
This split explains abstentions and does not change the joint rule.

### S356

Recomputed [S370](S370-PHASE.md) on frozen model events. Four cases
were waveform-lag sensitive, including three Q1 transfers and one drift
flag. Two of four have dual support for S341, one also for adjusted DAT.
Of the other five, four have dual support for S341 (three midpoint passes
and one Q1-only transfer). The last has a drift flag with no dual support,
consistent with [S371](S371-DRIFT.md). No dual support for original DAT
or midpoints on any of the nine. Two of 17 selected controls also lack
dual support. Across both groups seven disagreements favor the delivered
clock over the original reference by this joint test, seven remain open.

### Bar numbering and next step

Separately, 18 passing grids (nine per cohort) have a disputed first beat
of the bar. [S430](S430-BARS.md) found stable rotations but no single
correction. Keep numbering withheld. Do not shift pulses to fix bar labels.

S449 recommendation: check the five DJ anchor origins and PCM sample
coordinates against existing annotation provenance, then compare local
onset evidence at both phases around the direct anchor and through the
track with passing controls. Keep the two hypotheses separate. Stop this
line if controls are ambiguous or no new evidence distinguishes them.
No more global phase or tempo heuristics on these labels.

## Reproduction and resource evidence

Baseline 8f8aedf3, plan and initial selection 6901d66, process isolation
aa68499. Same WSL venv, audio and private base as S446. Work in a new
private directory. Preserve frozen outputs and record event hash before
grading. Only aggregate counts go into Git.

~~~bash
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
export PYTHONPATH="$tools"
cp "$base"/s446-20261219/{capture,delivery}.json .
cap="$tools/apta_s448_capture.py"
timeout 1800 python "$cap" "$base" select "$labels" D:/AI/LIBAPTA/outputs/apta-1.1-acceptance-review/audio
for i in {0..9}; do
    MALLOC_ARENA_MAX=1 timeout 1800 python "$cap" "$base" single "$i" </dev/null
done
python "$cap" "$base" assemble
mkdir local
(cd local && python "$tools/apta_s448_local.py" "$base" build_ext --inplace)
PYTHONPATH="$PWD/local:$tools" timeout 1800 python "$cap" "$base" decode
sha256sum events/*.json > frozen.sha
digest=$(sha256sum frozen.sha | cut -d' ' -f1)
for name in report check; do
    timeout 1800 python "$tools/apta_s448_score.py" "$base" "$labels" "$digest" "$name.json"
done
cmp report.json check.json
cmp report.json "$tools/../docs/rust/S448-RESULTS.json"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
~~~

The original single-process run hit the VM ceiling at song two. Fresh
processes reproduced song one byte for byte and finished ten in 1247.89 s
total, peak RSS 2613576 KiB. Standard madmom DBN exceeded the same limit
on song five. A private build narrows only Viterbi predecessor IDs after
checking state bounds. The installed model remains untouched. All four
available standard outputs matched byte for byte. Full private decode
took 52.45 s, peak 1726364 KiB. No changes to audio duration or chunking.
The actual retry used a fresh subdirectory and linked the original inputs.

Two initial scores matched. Two more with the separate model breakdown
matched, preserving the initial report after dropping that field (5.07 s
and 7.45 s, peak 77132 KiB). All 287 Python tests passed.

| SHA-256 | Artifact |
|---|---|
| 8cd541cae2048ab4e59a1927e38f4806a531f9a9e3acad083c6908b4fd16b786 | Private frozen DJ event manifest |
| 05ce8b564e9eff7e686464c9dd9906e438470de8a26e27e077345da7869a703e | Original aggregate |
| 599c731dc0741e40157a140fbd2c696ba59b916c8453b860d0c3eb57d997634f | Aggregate with model split |
