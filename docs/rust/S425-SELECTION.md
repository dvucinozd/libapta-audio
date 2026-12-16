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
