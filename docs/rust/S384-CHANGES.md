# S384 timing from changes in repeated patterns

Host diagnostic at 5569236 on 107 exposed arrangements. Preserve the
[S382 transfer](S382-TRANSFER.md) and [S383 alignment](S383-ALIGNMENT.md).
No detector, firmware or release changes.

## Decision

Reject replacement of the S383 reference check. S384 supported 52
clocks, retaining 20 of 32 and gaining 32 while losing 12. Another 43
remained unsupported. Only one of the six frozen proposals could be
graded and it matched the notated quarter note within 1%. The plain
median matched on that same case. The registered gate required all six
supported and correct with no lost S383 support. Do not pool grades.

| Group | Supported | Correct | Half | Double | Other error | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| Unchanged S341 deliveries | 31 | 25 | 0 | 3 | 3 | 40 |
| Plain median on missing rows | 21 | 9 | 5 | 2 | 5 | 15 |
| S381 proposals | 1 | 1 | 0 | 0 | 0 | 5 |

Of six proposals, four failed the lag check, four had competing peaks,
four failed the spread limit and two had weak evidence. Reasons overlap.
These changes describe reference availability. They cannot establish
a gain in detector accuracy across populations.

## Frozen diagnostic

Keep S383 clock eligibility. Bin positive MIDI note-on velocities every
10 ms, sum and take the square root. Divide the MIDI interval into four
quarters, ignoring the audio tail and zero filling any permitted shortfall.
Smooth both streams with [1, 2, 1]/4. In each quarter find the highest
centered MIDI autocorrelation at delays of 8 to 100 bins (first maximum).
Subtract a copy at this delay from each stream on the shared interval.
Center the differences for correlation. No BPM prediction enters alignment.

Require at least eight MIDI attack bins and eight positive changes at
attack bins reaching 20% of smoothed peak. Require residual norms at
least 10% of the respective centered input norms. Search ±1 s, require
normalized peak at least 0.10, margin at least 0.02 over any peak more
than 30 ms away, absolute lag at most 70 ms and range across quarters
at most 40 ms. No event adjustment or fitting.

## Checks and boundaries

128 tests passed. For 20 synthetic seeds with a repeating pulse and
irregular accents, all 100 offsets (0, ±50, ±150 ms) were located within
10 ms and classified correctly. Tests also rejected silence, periodic-only
activity, a missing quarter, 120 ms accumulated drift and 1% stretch.
Repeated grading was byte-identical.

A post-score negative control applied ±150 ms offsets and 1% stretch
to the stored audio onset envelopes, retaining length and zero filling.
None of the 156 perturbations on 52 supported cases passed. None of the
165 on already unsupported cases passed either. Only the former measure
loss of support from a known change. This does not resolve the five unknowns.

Stop tuning on this set. Seek a fresh full-song recorded collection with
independent beat annotation and documented provenance before considering
a port. Keep S341. No training, hardware or confidence qualification.

## Reproduction

Use the S383 environment and private S382 and S383 folders. One worker,
3 GiB VM, 1800 seconds per stage. Scoring took 12.03 s (156844 KiB peak
RSS), negative controls 12.84 s (156440 KiB).

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s384_score.py" "$s382" "$s383" scores.json
timeout 1800 python "$tools/apta_s384_offsets.py" "$s382" "$s383/render.json" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Protocol | 2bd3ac29ed83b16675a13e940387d2b4c0696f34e8de3e75f911df5dfd3974b2 |
| Scores | 6e2912b3b00bac5d785846cb40bd8e6089c6bafbb3066a2f022121c1cbff8dbc |
