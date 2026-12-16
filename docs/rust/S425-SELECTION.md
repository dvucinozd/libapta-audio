# S425 top-three selection audit

Parent ce9271ad4a554db5b0a2280e479e308bb7f24e11. Use all 299 S403
development inputs with S398 windows and S422 native traces. S408 and
DJ lack the same complete archived windows. No fresh holdout, training,
inference, firmware or change to S341. Artist overlap unknown.

Test whether the strongest unsmoothed peak consistently supports a
single S398 candidate despite the initial native search missing it.
Partition 12 s windows at 3 s hops by index modulo four. Within each
offset the windows do not overlap. Offsets share audio and are not
independent. Require a strict majority of all windows in every offset
with strongest peak within 1% of the same top-three candidate. Count
silence against support. No path vote, rank override or octave rule.
Bypass all S341 outputs and the 11 S422 gains. No grid or meter.

Freeze decisions before opening S420 clocks. Grade at 1%, per cohort,
separating availability by first matching rank from actual selections.
Split S356 by first estimate and scan reachability per S421. Account
for all 33 first misses, harm to good first choices, unsupported and
unresolved cases. Compare to simply using rank one. Reject any wrong
or unsupported selection or prior change. Require a corrected native
miss on S356 and outside. No tuning. One worker, 3 GiB VM, 1800 s per
stage. Stop on integrity failure, preserve attempts, retry repairs
only. Private records outside Git. A pass permits more host work only.

## Result — reject the selector

The 94 S341 outputs and 11 S422 gains bypassed selection unchanged.
Of 194 remaining cases, 175 have supported clocks. Access below
means a reference match within 1% at any S398 rank. The vote sees
no references. Rank one and access use supported cases only.

| Set | Remaining | Supported | Rank one | Access | Vote matches | Wrong | Unknown votes | No vote |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S356 | 47 | 47 | 35 | 43 | 21 | 3 | 0 | 23 |
| S386 | 32 | 28 | 10 | 27 | 6 | 5 | 3 | 18 |
| S402 | 69 | 58 | 26 | 57 | 15 | 20 | 5 | 29 |
| S387 | 25 | 23 | 12 | 20 | 5 | 4 | 0 | 16 |
| S390 | 21 | 19 | 10 | 18 | 5 | 2 | 0 | 14 |

On S356 the 30 outside-band cases had 28 accessible clocks
(21/5/2 by rank). The vote corrected 13, chose one half, one
double and one other mismatch, and withheld 14. The three
in-band misses had two accessible clocks (1/1/0) and no votes.
Of 14 correct initial estimates eight were confirmed and six
withheld. No correct initial estimate was replaced with an error.
All 24 selections here used local rank one.

Outside S356 the selector corrected 29 native misses and confirmed
two good first estimates. It also chose 22 half, one double and
eight other mismatches against charts, plus eight unknowns.
These are shadow choices on previously exposed development data.
They do not change the S341 grades or estimate DJ-library accuracy.

Post-score cross-tab on the same frozen choices: among 34 wrong
votes, 32 had a matching alternative in the list (2/3 on S356,
30/31 elsewhere). Only four votes used rank two. Three switched
from a matching local rank one to a mismatch (two half, one other)
and one lacked a clock. None used rank three. Strong peak support
across offsets cannot establish the intended beat level.

Close this vote. Keep S341. Next audit which candidate pairs can
be distinguished from the frozen numeric evidence. Compare the
32 wrong-with-alternative cases with matched correct selections
having the same rival ratios. Separate DAT from charts and slow
from fast controls. Check the S421 native scan candidates against
the local alternatives on S356 before paying for another search.
Do not tune the majority or automatically switch ranks.

## Reproduction

Frozen code fa4d523d0a518e8c3d90e98c55df45ea099381a9. S424 WSL
environment, empty private directory, pinned inputs via S403,
S422/S423, S421 and S420. All 250 Python tests passed. Selection
took 1.81 s at 56524 KiB peak RSS and first score 7.24 s at
107972 KiB. Two scores were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s425_select.py" "$base" > hash
for out in score check; do
    timeout 1800 python "$tools/apta_s425_score.py" "$base" "$(cat hash)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Choices | 7c650cc2c114754a52c3478ae9a3900f3b034aaaa15b223eb4d4e140dd4c1453 |
| Score | fc725ea5f104272c24e1f0ecc4a9acd0c9731bbf68bb8616d611540a27fbd51d |
