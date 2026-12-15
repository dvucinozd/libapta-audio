# S415 local support for three tempo levels

Parent d3df7074902f637454bf4c37d37fabe16c2af668. On all 34 exposed
S411 additions test whether local agreement of Beat This and madmom
can identify octave errors despite S412 whole-track instability.
Use pinned S412 events and PCM geometry. No new training, inference,
holdout or firmware. Training overlap unknown. Diagnostic only.

Divide each full duration into max(1, floor(seconds / 12)) equal,
nonoverlapping half-open windows so no tail is discarded. Apply the
S379 single-quarter fit per model per window. Require six events and
half-window span. Fit seconds against ordinal by least squares. Vote
within 1% of half, original or double S411 centi-BPM, without rounding.
Record insufficient coverage and outside rates separately. A joint
vote requires the same candidate from both. Count missing, outside
and conflicting windows in the denominator. Require a strict majority
of all windows for a track decision. Otherwise abstain. No tie break.

Freeze votes before reading grades. Replay S414 and earlier grades.
Report per-model and joint support, conflicts, coverage and track
outcomes by original group and switch presence. Score the proposed
rate within 1% of the original chart. For paired impact retain S411
on abstention and report abstentions separately. Require at least
one fix, no wrong new choice, no lost match and no decision on
unsupported charts. Reject on any veto without tuning. Passing only
permits planning separate transfer. Keep S341 and S411 grades fixed.
One worker, 3 GiB VM, 1800 s per stage. Stop on any integrity failure,
preserve artifacts and retry only repairs. Keep individual data private.

## Result — reject

The strict majority fixed six of ten octave disagreements but halved
one matching result. Retaining S411 on abstention would move chart
agreement from 22/32 to 27/32 with four unresolved half rates and
one new half rate. The two unsupported charts remain ungraded.
The regression veto applies regardless of net improvement.

| Votes across 661 windows | Half | Original | Double | Conflict | Outside | Missing |
|---|---:|---:|---:|---:|---:|---:|
| Beat This | 95 | 284 | 104 | — | 162 | 16 |
| madmom | 55 | 395 | 169 | — | 30 | 12 |
| Joint | 46 | 263 | 103 | 62 | 169 | 18 |

Joint votes covered 412/661 windows. Missing takes precedence over
outside, then conflict between two different eligible levels.

| Original group | Tracks | Half choice | Original | Double choice | Abstain | Fix | Loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Match | 22 | 1 | 16 | 0 | 5 | 0 | 1 |
| Half | 8 | 0 | 0 | 4 | 4 | 4 | 0 |
| Double | 2 | 2 | 0 | 0 | 0 | 2 | 0 |
| Unknown | 2 | 0 | 0 | 0 | 2 | 0 | 0 |

| S414 switch | Tracks | Joint votes / windows | Conflicts | Original | Fix | Loss | Abstain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Present | 16 | 160/303 | 43 | 7 | 1 | 0 | 8 |
| Absent | 18 | 252/358 | 19 | 9 | 5 | 1 | 3 |

Doubling agreed with the chart in four of four changes. Halving agreed
in two of three. This directional split is exploratory after seeing
the grades. Keep S341 and the S411 rejection. Do not remove the failed
direction and claim a pass on the same tracks. Next check availability
of a separate development cohort with true slow controls and half-rate
errors. Before fresh scoring, register a doubling-only diagnostic with
unchanged window votes, strict majority and zero regression tolerance.
No formal holdout or embedded model integration.

## Reproduction

Host source 385cc9fd91836ad84229654bec9a5a8b10ca8221. Use the S414
environment in the completed S412 folder and a fresh private output
directory. All 218 tests passed. S414 and earlier grades replayed
exactly. Independent covariance fits reproduced all 1322 model votes
and all 34 majority decisions. Scores were byte-identical across two
runs. Capture took 1.80 s at 43536 KiB peak RSS and first scoring
14.83 s at 108924 KiB. These timings exclude model inference.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s415_votes.py" "$base" "$d/capture.json" > "$d/log"
for out in score check; do
    timeout 1800 python "$tools/apta_s415_score.py" "$base" "$d/capture.json" "$(cat "$d/log")" "$d/$out.json"
done
cmp "$d/score.json" "$d/check.json"
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 2effe891b05c027ea535235b40dfa0b5ced0cdf1cf105d600259fa7e9070718f |
| Scores | 3bba9a2573e6a9e05ee0da7410e15713b9aa1b838e6a2284ec9929b8fa937c86 |
