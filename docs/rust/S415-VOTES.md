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
