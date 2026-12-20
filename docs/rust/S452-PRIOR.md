# S452 · Keep the tempo prior

[Plan](S452-PLAN.md) · [Results](S452-RESULTS.json) · [Previous diagnostic](S451-GRID.md)

**Reject direct replacement.** The raw maximum recovers nine triple-meter
clips and loses all four former hits. Even retaining both winners could
cover only 13/50 before refinement. On whole songs the count drops from
142 to 63 with nine gains and 88 losses. Removing the prior leaves 37/50
triple clips outside both windows. The prior alone cannot explain the gap.

| Development group | Graded | Weighted hits | Raw hits | Gained | Lost | Both miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3/4 clips | 50 | 4 | 9 | 9 | 4 | 37 |
| 4/4 clips | 665 | 356 | 264 | 94 | 186 | 215 |
| 3/4 drum renders | 4 | 2 | 1 | 0 | 1 | 2 |
| 4/4 drum renders | 11 | 8 | 6 | 2 | 4 | 1 |
| DJ full songs | 59 | 57 | 9 | 0 | 48 | 2 |
| DAT full songs | 119 | 85 | 54 | 9 | 40 | 25 |
| Total | 908 | 512 | 343 | 114 | 283 | 282 |

Each hit places the reference inside the continuous ±2.5% search window.
Both maxima came from the same PCM pass before scoring. The winning lag
changed on 667 graded rows. All 934 original outputs matched byte for byte.
Excluded 25 unknown meters and one unsupported alignment. Zero unavailable
winners among graded rows. Absent counter keys mean zero. The probe never
substituted the raw winner into refinement, phase, grid or meter delivery.
No final accuracy, transfer, hardware timing or release claim. Both whole-song
cohorts are 4/4. Keep S341 and native beat-only delivery unchanged.

## Reproduction

The first run (7c98c0e, 95.44 s) stopped before grading on the first
DJ header. The corrected run used input.wav as in S446. See the plan.
Capture and scorer frozen at 2477432b49496d1515219176559b67ce427927c6.
Use the private S451 WSL environment, Python 3.12.3, rustc 1.95.0,
one worker, 3 GiB virtual memory, S451 inputs and S446 audio and labels.
Run in a new private directory with absolute paths and PYTHONPATH=$tools.

```sh
umask 077
ulimit -v 3145728
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ln -s "$base/s446-20261219/capture.json" capture.json
timeout 1800 python "$tools/apta_s452_capture.py" "$base" "$audio"
digest=$(sha256sum paired.json | cut -d' ' -f1)
for out in score.json repeat.json; do
  timeout 1800 python "$tools/apta_s452_score.py" "$base" "$labels" "$digest" "$out"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

All 302 tests passed. Reproduced S451 weighted maxima and S446 aggregate
checks. Probe SHA-256 `4c79fe5bba7eb747df69530966d6a894eadd8c9dcae32fcfd6711175644cbf00`.
Paired file `57cf908d65c53873f6b61b83cabfb8a061f9c89a2bb2a7f89934c6116b60968d`.
Identical reports `0e1209031bc2610cf815c48bea228dcb9e93b012bb570543bf3db67123dd16c6`.
Capture including build took 480.17 s (293780 KiB peak RSS).
Scoring took 8.68 and 7.94 s (maximum 81856 KiB peak RSS).

## S453 proposal

Before implementing another selector, measure the upper bound of a fixed
shortlist of three distinct weighted correlation peaks, retaining the
original winner. Use the existing S451 traces first. Freeze peak separation
and tie handling before scoring. Count how often any window covers the
reference, especially among the 37 double misses. Report 4/4 controls.
This oracle can rule out a weak shortlist but cannot choose a deployable
winner. Keep direct prior removal closed.
