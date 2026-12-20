# S457 · Half-clip persistence

Base 361d37e871cd4687ab19c334831b3ae63caad648. Exposed host diagnostic
only. Hypothesis: the omitted reference peak recurs in both halves
more often than the two higher-ranked raw alternatives. No change to
the first winner, three slots, prior, selector or published output.

Replay the S451 ordered 740 clips, verify PCM, split at floor(n/2)
without overlap or padding and keep the odd sample in the second half.
Use the pinned S452 executable independently on each half. Freeze S453
positive raw peaks from lags 19..140 before opening labels. Record
silence or short input as unavailable, count as no recurrence. Pin
the capture. Reproduce S456 aggregate and the S454 supported subset.

Primary groups are S456 raw-only budget misses (10 triple, 75 quadruple).
Choose the highest S456-ranked raw reference hit separate from all kept
windows. Compare only to slots two and three, both raw peaks ranked
ahead. The first winner is protected and may be off a raw peak.
A full lag k recurs if each half has a raw peak j with
abs(j/k - 1) <= 0.025 (S454 window around j covering 5625/k).
Compare binary recurrence within clip. Count wins, ties and losses against
each slot. Advance only if wins exceed losses pooled across the two
slots separately in both meters. Otherwise close this direction.
Also report how often the reference alone recurs or could displace
at least one nonrecurring extra. This uses labels and gives no selector.

For covered controls report persistence of the S456 matching slot versus
each other slot, separating protected first hits from extra hits.
Report overlap, other misses, unsupported and unknown counts separately.
No new audio collection, transfer, tuning or hardware. One worker,
3 GiB VM, 1800 s per stage plus S382 process caps. Commit after synthetic
checks before real capture. Repeat scoring byte for byte. Fail closed
on integrity or resource error, only documented technical repairs.
Keep per-clip evidence private.
