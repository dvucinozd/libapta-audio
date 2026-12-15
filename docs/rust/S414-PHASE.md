# S414 paired local clocks

Parent 0224ad6. Test whether madmom keeps a continuous pulse across
each Beat This octave boundary on all 34 exposed S412 pairs. No new
inference, training or holdout. Training overlap unknown. Use frozen
event seconds only. No chart input to the diagnostic.

Enumerate every S413 switch with its two steady eight-interval blocks.
Controls are the earliest nonoverlapping 16-interval spans per track
with steady halves within 10% of each other and no shared intervals
with any switch span. Count spans and distinct tracks separately.

Use the same time spans for madmom, assigning intervals by midpoint
to half-open windows. Require three or more steady intervals per side
and events bracketing the boundary. A continuous clock requires both
median periods and the crossing interval within 10% of the left median,
plus a phase check. Extrapolate from the last event at or before the
boundary using the left median. Require at least 80% of right-hand
events through the end within 10% of a cycle of their predicted times
by ordinal, with at least three events. Report unsupported separately.

Compare each side with Beat This at equal, double or half period
within 10%. For phase, match at least 80% of slower events to nearest
faster events within 10% of the faster period. Use Beat This as queries
at equal rate. Require three queries, include endpoints and permit
nearest neighbors outside the span. Report shared phase at different
levels separately from exact rate and phase. Report which Beat This
side matches the continuing clock, including neither and unsupported.

Freeze before pairing with prior groups. Require full S413 capture
and score replay, unchanged S412 grades and exact switch-track flags.
Stop on integrity error, preserve failures and retry only repairs.
One worker, 3 GiB VM, 1800 s per stage. Keep individual traces private.
No retuning or musical truth claims. Keep S341 unchanged.

## Result

The 16 Beat This switch tracks contained 27 boundaries. At least one
boundary passed madmom continuity on 15 tracks, but every boundary
passed on only nine. The 905 control windows covered all 34 tracks.
All control windows passed continuity on 15 tracks. No control shared
an interval with another control or switch on the same track.

| Region | Windows | Continuous | Phase failed | Period failed | Unsupported |
|---|---:|---:|---:|---:|---:|
| Switch | 27 | 18 | 8 | 0 | 1 |
| Control | 905 | 809 | 75 | 0 | 21 |

Continuity passed on 66.7% of switches and 89.4% of controls including
unsupported spans in the denominators. These descriptive counts weight
tracks unequally. The phase check includes accumulated timing error
from the extrapolated period. A failure need not be a phase jump.

| S411 group | Switch tracks | Boundaries | Continuous | Same rate and phase before only | After only | Neither |
|---|---:|---:|---:|---:|---:|---:|
| Match | 11 | 19 | 13 | 2 | 10 | 1 |
| Half | 3 | 6 | 3 | 0 | 3 | 0 |
| Double | 0 | 0 | 0 | 0 | 0 | 0 |
| Unknown | 2 | 2 | 2 | 2 | 0 | 0 |

Among the 18 continuous windows, madmom matched the faster Beat This
side in 14 and the slower in three. The opposite side retained shared
phase at a factor of two in all 17. One window had only shared phase
at unequal rates and an offset on the equal-rate side. Among 809
continuous controls, 743 matched at equal rate and phase on both
sides, eight on one side and 58 on neither.

All three continuous half-group windows and nine matching-group
windows showed the same slower-to-faster Beat This transition with
madmom aligned to the faster level throughout. This cannot identify
a wrong S411 rate by itself. Seven of ten disputed tracks have no
switch. Do not select a rate from the transition or change S341.

Next measure local model support for the delivered S411 rate and its
half and double on uniform time windows across all 34 tracks. Freeze
votes without charts, report coverage and conflicts by track including
no-switch controls, then compare with original grades. Preserve unknowns.

## Reproduction

Host source 33dacb85e1b5e1d86dcd8e856285cc32ce30f4fa. S413 environment,
completed S412 working folder and fresh private output directory.
All 215 tests passed. S412 and S413 replayed exactly. Capture took
1.77 s at 40828 KiB peak RSS and first scoring 10.95 s at 108760 KiB.
Two scoring passes produced identical bytes.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s414_phase.py" "$d/capture.json" > "$d/log"
for out in score check; do
    timeout 1800 python "$tools/apta_s414_score.py" "$base" "$d/capture.json" "$(cat "$d/log")" "$d/$out.json"
done
cmp "$d/score.json" "$d/check.json"
```

| Private artifact | SHA-256 |
|---|---|
| Capture | d9ed75afedf70e076da936e329f332bb34e8750c95a1dab39793bf4b0f8518d7 |
| Scores | a7200ee68b4aeeaa9fa6e183092c82540de36b65740d4902bd6555c363d7fee4 |
