# S404 paired quiet transitions

Parent 1ab4fc4. Host stress test on all 19 S403 proposals selected
without grades. Preserve original PCM hashes, raw decisions and
reference labels. Verify the baseline S380 windows and S401 peaks.
Apply a single 24 dB attenuation over four whole seconds centered
at floor(duration/2), with linear 5 ms ramps immediately outside
the dip. No samples added or removed. Check S402 quiet criterion
on both versions. No alternate placement or retry if the dip fails.

Reprocess through S341, S398, S399 and S401 at 12 s. Separate changes
in S341 bypass, proposal, and local flags at the original rate. Also
report routed veto at the new proposal. Compare before and after
using frozen S403 scores only after hashing all outputs. Any changed
rate, lost correct proposal or additional veto on a correct proposal
rejects invariance. Report unknown and half separately. No promotion,
training, tuning, natural-break or hardware claims. Preserve failed
runs, private PCM and individual results outside Git. S402 resource
limits and environment.
