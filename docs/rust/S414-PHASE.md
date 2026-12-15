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
