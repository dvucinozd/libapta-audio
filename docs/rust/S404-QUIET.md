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

## Result at b264ddb35eae59429d866d4b06cc4e750ada66ed

Reject invariance. The midpoint met the quiet criterion on 0/19
originals and 19/19 attenuated versions. The fixed-rate S401 check
added zero vetoes on 17 correct proposals. The unsupported proposal
remained flagged. The half-tempo proposal became absent.

| Route after attenuation on originally correct proposals | Count |
|---|---:|
| Same proposal and no veto | 11 |
| Changed proposal and no veto | 1 |
| S399 abstention before local veto | 4 |
| S341 now delivers, bypassing S399 | 1 |

The changed proposal remained inside the original DAT 1% tolerance
on a secondary check. The new S341 delivery was not graded here.
The four losses precede the local rule. Next replay the quarter votes
and S398 candidate ranks on the same pairs to distinguish lost
candidate support from vote rejection. Do not tune the local veto.

The first attempt at 7c10c3f stopped on the original raw output.
Only the temporary track stem differed. PCM, windows, rates and
local peaks matched. Restoring input.wav preserved the exact check.
All 19 originals then replayed, and both versions matched the control
probe on all pairs. Capture 52.64 s, peak RSS 243908 KiB. 184 tests
passed. Two score runs matched byte for byte.

```sh
timeout 1800 python "$tools/apta_s404_quiet.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s404_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 7528e632a61f2412a6adf2d3f9d9b3886de9f2acf75f56b12571011a2be6643c |
| Scores | de3c4313d3274a1fae29361194110be5216974c62f7ec18a6f8e5395b75f786c |
