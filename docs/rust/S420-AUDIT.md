# S420 archived delivery audit

Parent 5cb6ee816d2a15a8782def58587f5603880e1a47. Audit the frozen
S341 output population underlying S405–S419. No new estimator, model
inference, PCM decode or hardware. One row per unique decoded PCM
hash across S403 and S408. Report each cohort separately. Prior
development exposure, alternate masters and training overlap preclude
generalization. Do not mix in short clips, prefixes or other suites.

Use the S341 raw parser. Distinguish grid, BPM only and abstention.
Use original S356 DAT and EXT checks and S386 chart clocks at 1%.
Keep missing chart support explicit including abstentions. A matching
rate does not certify grid phase or meter. Report S411 only on the
four cohorts with complete retry coverage, including fast outputs.
Verify prior bypass, retry scope and no extra grids. S403 proposals
and rank-one shadows are separate counterfactuals. No new labels or
changed scores. Stop on any pairing or replay failure. Keep individual
results private. One worker, 3 GiB VM, 1800 s cap.

After inspecting the initial disagreement distribution, describe
delivered / reference ratios within 1% of 1/2, 2, 2/3, 3/2, 3/4
and 4/3. Replay S398 rank order and report reference-assisted
reachability on the S403 abstentions. Exploratory attribution only.

## Result — prioritize reliable final tempo coverage

The 402 unique PCM hashes produced 99 final S341 deliveries and 303
abstentions. Of 96 deliveries with a supported clock, 82 match and
14 disagree. None of the 96 is half tempo. This says nothing about
the three ungraded deliveries or other music. Of 364 inputs with a
supported clock, 268 lack a final tempo. An abstention here does not
describe early preview behavior, Rekordbox imports or device playback.

| Set | Inputs | Grid | BPM only | Match | Disagree | Ungraded output | Absent with clock | Absent without clock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S356 DAT | 119 | 52 | 9 | 58 | 3 | 0 | 58 | 0 |
| S386 | 44 | 12 | 0 | 11 | 1 | 0 | 28 | 4 |
| S387 | 32 | 4 | 3 | 5 | 2 | 0 | 23 | 2 |
| S390 | 26 | 5 | 0 | 4 | 1 | 0 | 19 | 2 |
| S402 | 78 | 4 | 5 | 2 | 4 | 3 | 58 | 11 |
| S408 | 103 | 3 | 2 | 2 | 3 | 0 | 82 | 16 |
| Total | 402 | 80 | 19 | 82 | 14 | 3 | 268 | 35 |

These are descriptive counts across differently selected sets. All
119 S356 Rekordbox clocks passed the archived checks. The remaining
283 are chart proxies with 245 stable clocks, 35 variable maps, two
coverage exclusions and one range exclusion. The chart sets include
deliberately matched slow and fast tracks. Do not extrapolate their
mix to a DJ library. Other archived suites remain separate in
[S363](S363-AUDIT.md).

| S341 output | Graded | BPM matches | 2/3 | 3/2 | 3/4 | 4/3 | 2x | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Grid | 78 | 73 | 3 | 1 | 0 | 0 | 1 | 0 |
| BPM only | 18 | 9 | 5 | 0 | 1 | 2 | 0 | 1 |

All eight 2/3 disagreements are against charts. S356 has three
tempo-only disagreements and all 52 grid rates agree. Only 43 of
those grids pass the original timing check and eight of 20 meter
deliveries pass the joint check. Keep these separate. S405 corroborated
the reference on two of seven earlier tempo-only disputes. Neither
the chart labels nor the ratio clusters justify automatic correction.

## Counterfactual outputs

The S411 retry covered 213 S341 abstentions across 239 inputs.
All 26 prior deliveries were byte-identical. The other 163 inputs
(S356 and S386) have no retry in this comparison.

| Set | Retries | Added matches | Half | Double | Ungraded | Still absent |
|---|---:|---:|---:|---:|---:|---:|
| S387 | 25 | 6 | 0 | 1 | 0 | 18 |
| S390 | 21 | 5 | 0 | 2 | 1 | 13 |
| S402 | 69 | 18 | 6 | 1 | 1 | 43 |
| S408 | 98 | 22 | 8 | 2 | 2 | 64 |
| Total | 213 | 51 | 14 | 6 | 4 | 138 |

The 14 half rates belong exclusively to rejected retry additions in
this comparison. S417 addressed four of the six S402 cases offline.
Separately, on the 205 S403 abstentions the S399 route proposed 17
matches, one half rate and one unknown. The remaining 186 unselected
rank-one shadows contained 87 matches, 45 half, eight double, 28
other and 18 unknown. These populations overlap S411. Never add
their counts or treat an unselected candidate as a user-visible error.

## Next decision

Keep S341. End the S411 doubling work. Focus S421 on the 58 S356
abstentions, with all 61 delivered controls protected. The S398
diagnostic ranking matches DAT at rank one on 46, rank two on six
and rank three on two. Four have no top-three match. Across the 186
supported S403 abstentions the corresponding counts are 104, 42,
30 and ten. This is a label-assisted ceiling, not attainable accuracy.

First trace the native stop stage and candidate availability on the
58 cases. Cross-tabulate with the archived ranking and seven matching
S399 proposals. Identify whether the bottleneck is candidate access,
ranking or a downstream rejection before writing a new fallback.
The [S409](S409-STOPS.md) attribution on S408 cannot be assumed on
DAT. Preserve the 61 outputs and compare any future change against
all six cohorts, with no incorrect or unsupported additions. Keep the
nine tempo-only disagreements as a separate reliability task.

## Reproduction

Audit source 6c45921548886c48efc6c3d73b058f735f2a32ed. Use the S419
WSL environment with original DAT and EXT files mounted and a fresh
private directory. The two final aggregate reports were byte-identical
and reproduced initial counts before the exploratory ratio breakdown.
All 232 tests passed. First final run took 9.04 s with peak RSS
99284 KiB. No firmware or library changes.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
for out in final check; do
    timeout 1800 python "$tools/apta_s420_audit.py" "$base" "$out.json"
done
cmp final.json check.json
```

Aggregate SHA-256 `a3387c2ea5c38f7ec4384fa47b65b347f2f3d558c84bd64d15fa2d5ff979229b`.
