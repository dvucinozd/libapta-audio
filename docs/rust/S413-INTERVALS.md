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

## Result

All 34 pairs reproduced S412 exactly. Of 68 streams, 36 were stable
and 32 unstable. Editing 23 gaps and 13 splits on diagnostic copies
restored stability in zero streams and lost stability in zero. One
stable rate changed numerically. No edited rate entered a vote.

| Stream | Count | Gap | Split | Either isolated | Octave switch | Drift | No signature |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beat This unstable | 26 | 12 | 8 | 16 | 16 | 1 | 5 |
| Beat This stable | 8 | 1 | 0 | 1 | 0 | 0 | 7 |
| madmom unstable | 6 | 0 | 0 | 0 | 0 | 1 | 5 |
| madmom stable | 28 | 0 | 0 | 0 | 0 | 2 | 26 |

Columns overlap. Counts are streams with a signature. The switch
test describes the original events only. Ten unstable streams showed
none of these patterns. Absence of a signature leaves the cause open.

| S411 group | Pairs | Beat This unstable | With switch | madmom unstable |
|---|---:|---:|---:|---:|
| Match | 22 | 15 | 11 | 2 |
| Half | 8 | 7 | 3 | 2 |
| Double | 2 | 2 | 0 | 1 |
| Unknown | 2 | 2 | 2 | 1 |

In 12 of the 16 switch pairs madmom was stable over quarters.
That coarse test cannot establish which clock it followed locally.
Switches also appeared on 11 chart matches. Reject isolated edits
as a sufficient repair and avoid using switches as a rejection rule.
These are event patterns only. The underlying musical pulse remains
unverified. Keep S341 and all original scores.

Next compare model intervals on identical time spans on both sides
of each transition. Check which side, if any, retains phase alignment
with madmom, including controls and unchanged regions. Keep ambiguous
and unsupported spans separate. Use frozen events without retraining.

## Reproduction

Host source 541f26b2c906fd47ef1fe53d96796dac5a1c310b in the S412
environment. From the completed S412 folder with the pinned event
manifest and score.json, use a fresh private output directory. All
211 tests passed. Capture took 1.81 s at 43616 KiB peak RSS. First
scoring took 10.88 s at 108112 KiB. Two scores were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s413_intervals.py" "$base" "$d/capture.json" > "$d/log"
for out in score check; do
    timeout 1800 python "$tools/apta_s413_score.py" "$base" "$d/capture.json" "$(cat "$d/log")" "$d/$out.json"
done
cmp "$d/score.json" "$d/check.json"
```

| Private artifact | SHA-256 |
|---|---|
| Capture | eefcb039e3373cff75e081fab5f23a5cb9fcfb0e798bb49b24156b8b06bac27c |
| Scores | 457ff487c077759e1165aac86c1dbd005924b1e17d5ecd1a9372096f22768831 |
