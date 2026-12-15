# S413 local interval audit

Parent 1ea28a32a3452acc81a330d22472a25b010b52b9. Exposed development
events only. Test whether isolated missing or extra events suffice to
explain S379 instability, versus sustained octave switches, drift or
unexplained variation. No inferred truth, inference rerun or selection.
Use both beat streams on all 34 frozen S412 PCM identities, in order.
Keep original events, S379 rates and all S411/S412 grades unchanged.

Predeclare these descriptive signatures on adjacent intervals in seconds.
Use a local median with every interval within 10% for a steady block.
Compare two adjacent steady eight-interval blocks at every boundary
for a period ratio within 10% of two, either direction. For drift require
four consecutive steady eight-interval blocks, strictly monotone medians,
adjacent changes at most 4% and net change at least 4%, relative to
the earlier median. Scan every starting offset.

Require four steady intervals on each side together for isolated
events. A gap spans twice the flank median within 10%. A split has
two pieces each between 25% and 75% of that median, summing to
one period within 10%. In a separate diagnostic copy only, insert
the midpoint of each gap and omit each split interior. No iteration.
Recompute S379 stability on that copy and report both gains and
losses, without replacing votes. Count signatures per stream with
overlap and report unstable cases without signatures and without
recovery. Separate prior matches, disagreements and unknowns.

Freeze diagnostics before loading labels. Replay S412 exactly and
verify PCM, geometry and prior rates. Stop on any mismatch or missing
entry. No parameter tuning, grade changes, model training, hardware or
holdout access. Unknown training overlap. Single worker, 3 GiB VM,
1800 s per stage. Keep individual traces private. Only integrity
repairs permit retry, preserving failed attempts.
