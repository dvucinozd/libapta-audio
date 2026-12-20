# S458 · Whole-song inventory and limited chart replay

Parent 3972cdeb21c6fbdf2b23acf9f40922bf2344c693. Inventory exposed
development sources only. Require complete recorded arrangements 60–600 s,
independent beat timestamps and downbeats, explicit consistent 3/4 or
4/4, known source, overlap review and exact audio binding for direct
evidence. Separate renders, excerpts, score clocks and chart proxies.

Initial metadata inspection found two constant three-beat charts among
285 prior osu! packages. Each contains one timing anchor. Prior S341
captures already exist. These cannot qualify as direct annotations.
Before replay pin the five historical manifests, check chart/audio
binding, decoded identities, duration, artist tags and exposure.
Check S373 live beat positions and S446 duplication. Retain all
constant triple charts with one explicit point, positive period,
40–300 BPM, anchor in first 20%, MP3 and known in-range PCM.
Use nearest single-anchor four-beat control within 5% BPM in the
same cohort, then nearest duration and package order. Require distinct
case-folded artists and PCM without replacement. No hand substitution.

Use frozen S341 control, original decode settings, PCM and prior output
parity where available. Report only aggregate tempo agreement within 1%,
half/double, grid presence and raw meter agreement. No bar phase or
actual beat accuracy from extrapolated anchors. No tuning, transfer,
reserved evaluation, firmware or change to S341. One worker, 3 GiB VM,
1800 s stage, S382 subprocess caps. Freeze implementation after synthetic
checks before replay. Repeat exact aggregate, preserve incomplete runs,
document technical retries. Keep all identifiers and media private.
