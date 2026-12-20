# S456 · Weighted scores at raw peak locations

[Plan](S456-PLAN.md) · [Results](S456-RESULTS.json) · [S455](S455-LOCATIONS.md)

**Reject this shortlist.** Only one of 13 raw-only triple hits survived
(required seven). The S341 first candidate was identical on every clip.
Replacing the other slots lost one S453 hit in 3/4 and 15 in 4/4.
Preserve S341 and native beat-only delivery.

| Supported clips | S341 first | S453 up to three | S456 up to three | Gained vs S453 | Lost vs S453 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3/4 (26) | 3 | 5 | 5 | 1 | 1 |
| 4/4 (537) | 315 | 392 | 387 | 10 | 15 |

All supported lists filled three slots. The 3/4 second slot added two
hits and the third added zero. The 4/4 slots added 44 and 28. All changes
relative to S453 occurred on GTZAN. This comparison uses the S454 timing
subset throughout. The original S453 report covered a broader population.
Exclude 25 unknown meters, 24 unsupported triple and 128 unsupported
quadruple clips. Omitted counters are zero.

| Raw-only cases from S455 | Recovered | Outside budget | Overlap |
| --- | ---: | ---: | ---: |
| 3/4 (13) | 1 | 10 | 2 |
| 4/4 (91) | 8 | 75 | 8 |

Outside budget means a reference peak could fit without overlapping any
retained window but two other extras ranked ahead. Overlap means all
reference peaks conflict with retained windows. Of 16 lost S453 hits,
15 failed on budget and one lacked a raw reference peak. Merely preserving
peak positions leaves the ranking problem open.

These are upper bounds using reference knowledge to accept any candidate
within the S454 continuous window. No automatic selection, final BPM,
grid or meter change, independent transfer or hardware trial.

## Reproduction

Frozen source 128b6b21327be554d6f3be155f9dd14ff102cbde. Use the private
S455 WSL environment (Python 3.12.3) in a new directory. S455 vectors
and S453 archive hashes are pinned. The scorer reconstructs the frozen
lists before grading and verifies the S455 aggregate.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in a b; do
  timeout 1800 python "$tools/apta_s456_rank.py" "$base" "$i.json"
done
cmp a.json b.json
digest=cbc31d3a58375f19c8896ae4e6d7af1a4a0827657909ef9509139ad4cc9aa91f
for i in score repeat; do
  timeout 1800 python "$tools/apta_s456_rank.py" "$base" "$i.json" a.json "$digest"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

All 740 lists reproduced in 1.02 and 0.93 s (peak 52600 KiB). Scoring
took 1.22 s twice (maximum 55984 KiB). Both reports have SHA-256
`0c591124e08c4bf269dc22a7a97cc7916bccf09670727e0c6c8c319da4cb3df0`.
All 314 tests passed.

## S457 proposal

Before testing any more ranking formulas, check whether the raw reference
peaks repeat across non-overlapping time halves. Compare their persistence
to the higher-ranked distractors on budget misses and to covered controls
in both meters. Register the comparison before measuring. If persistence
cannot distinguish them, close this ranking direction. Keep the three-slot
limit and do not change production output.
