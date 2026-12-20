# S457 · Half-clip persistence does not resolve triple-meter ranking

[Plan](S457-PLAN.md) · [Results](S457-RESULTS.json) · [S456](S456-RANK.md)

**Close this ranking direction.** On the ten supported 3/4 clips where
a reference peak fell below the two extra slots, that peak recurred on
six clips. The higher-ranked extras recurred on eight and six. Only one
clip had a recurring reference with neither extra recurring. The 4/4
comparison favors the reference, but the registered test required an
advantage in both meters. Keep S341 and native beat-only delivery.

## Paired results

Each comparison is a win when only the reference candidate recurs, a loss
when only the rival recurs, and a tie otherwise. Each clip contributes
two dependent comparisons. Recurrence means a raw local peak within the
registered window in each half. It does not test beat phase or final BPM.

| Budget misses | Reference recurs | Slot 2 recurs | Slot 3 recurs | Wins | Ties | Losses | Beats at least one rival |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3/4 | 6/10 | 8/10 | 6/10 | 3 | 12 | 5 | 2/10 |
| 4/4 | 58/75 | 50/75 | 42/75 | 45 | 84 | 21 | 36/75 |

Only 9/75 quadruple references recurred alone. Reference labels identify
the omitted candidate after capture. No switching rule was run.

| S456 covered controls | Matching slot recurs | Wins | Ties | Losses |
| --- | ---: | ---: | ---: | ---: |
| 3/4 first | 3/3 | 3 | 3 | 0 |
| 3/4 extra | 2/2 | 1 | 3 | 0 |
| 4/4 first | 286/315 | 176 | 413 | 41 |
| 4/4 extra | 65/72 | 13 | 119 | 12 |

Controls compare the matching slot with both remaining slots in order.
The 119 ties in 144 comparisons for 4/4 extra hits illustrate limited
discrimination. Remaining supported clips comprise 2/8 overlap and 9/67
other misses respectively for triple/quadruple meter. Exclude 25 unknown
meters and 24 triple and 128 quadruple clips lacking S454 support.
Absent counters mean zero. These short exposed clips do not establish
whole-song behavior, independent transfer or target performance.

## Reproduction

Capture 0a1c7a132fa3ad104be476b034a4adb4d6cb7ada, scorer
7b0a51fa3ae414a1f05ddc06cf57883503d6d659. Use S456 private WSL
environment (Python 3.12.3) and S452 pinned executable. Each half is
processed independently from PCM with its own normalization. Start in
an empty private directory.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
timeout 1800 python "$tools/apta_s457_halves.py" "$base"
digest=72fedcc401c21bff0a7c7014ad15d2c66ec10e6edea6af89ae6982f981e57083
for i in score repeat; do
  timeout 1800 python "$tools/apta_s457_score.py" "$base" "$digest" "$i.json"
done
cmp score.json repeat.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

All 1480 halves available, 740 PCM identities verified. Capture 103.74 s
and 56076 KiB peak RSS. S456 report reproduced. Two identical scores in
2.22 and 2.17 s, peak 56912 KiB. SHA-256
`7c60029de78c51bfba2c8c2d9e7268c718d383ace8fece228db39094e9925b7b`.
All 320 tests passed.

## S458 proposal

Return to whole-song evidence. Inventory permitted development recordings
with independently sourced 3/4 beat and bar annotations and comparable
4/4 controls. Check duration, annotation provenance, duplicate recordings,
artist overlap and prior exposure before running S341. The S446 whole-song
controls use four-beat references. Keep drummer renders separate from
recordings of full arrangements. If no eligible triple recordings are
available, document the gap and a concrete acquisition plan. Do not tune
another ranking rule on these clips or open reserved holdouts.
