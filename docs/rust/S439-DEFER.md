# S439 PLAY before page rendering

**Passed the registered cancellation checks.** Three independent
COM3 boots of one diagnostic image. Ruzina s312 returned to ota_0
after each run, keep ESP_OK, Dec 15 2026 02:37:31, both media ready,
controller present and both decks idle. No production default change.

Repeat [S438](S438-FOLLOW.md) with the same scripted layout changes,
music and opposite deck playback. Clear the still-displayed surfaces
first. Keep the requested Slint tab dirty for the next ordinary frame.
A serial acknowledgment from the owner follows disposal of the job.
Bound additional waits to two panel refreshes. The verifier requires
the acknowledgment and removal refresh before the next scene starts.

| Scenario | N | S438 worst clear ms | S439 worst clear ms | Worst release ms | Latest next receipt from PLAY ms |
|---|---:|---:|---:|---:|---:|
| Unchanged | 12 | 30.481 | 28.734 | 13.778 | 78.128 |
| Enter Library | 6 | 109.208 | 29.247 | 13.222 | 193.213 |
| Return to Overview | 6 | 94.377 | 28.475 | 14.335 | 176.570 |

All 24 local clears below 35 ms. Zero release timeouts or late
publications. All 12 deck 1 work stops below 50 ms, maximum 10.183 ms.
Deck 2 used Web Remote after BPM and has release and refresh evidence
only. No direct worker stop marker there. Both decks advanced.

Label readbacks were black. Old miniature hashes agreed across decks
and boots per load. Each destination hash matched the S438 reference
and a forced redraw. The injected transitions changed geometry and
rendered all 600 rows on the following frame. These are buffer and
panel counter checks. No optical, touch or listening qualification.

| Boot | WAV | BPM | Beats | Panel s | Initial packet errors | Mixer samples |
|---|---|---:|---:|---:|---:|---:|
| 1 | 02 | 123.10 | 0 | 51.550001 | 4 | 39 |
| 2 | 01 | 136.98 | 1369 | 50.991800 | 0 | 39 |
| 3 | 03 | 126.00 | 1260 | 51.060602 | 2 | 39 |

All fingerprints unchanged. No USB error growth during measured load,
watchdog or mixer underrun. Minimum margin to 52 s was 0.449999 s.
The compact layout schedule covers four deck 1 cancellation phases.

## Timing boundary and S440

Destination confirmation is later than the old combined S438 receipt.
The median interval from clear to the next recorded refresh was
163.944 ms entering Library and 148.066 ms returning to Overview.
Serial reports and buffer hashing precede the ordinary frame. The
slow-frame path can wait two extra refreshes before recording event
165. The receipt is an upper bound on the first destination refresh.

Measure completion of destination drawing and its first subsequent
refresh before those pacing waits. Buffer diagnostic messages until
after both receipts. Preserve audio pacing and the cancellation
checks. Exercise superseding tab input and interrupted transitions
before promotion. Keep the signed s312 return after each cycle.

## Evidence

Companion source 77fbaf4e5cfc7170d46c739b5d3f7cfad351b3f8,
verifier 88fdb9396347ad11a018d781fa20646d5d591646.
Target Clippy passed for the matrix and separate deferred, local and
preview configurations. 234 host tests passed, one manual benchmark
ignored. 20 verifier tests passed. The S438 failure report reproduced
byte for byte. verify_follow.py --deferred exited 0 on all three
numbered captures. Repeated verification produced identical output.

| Artifact | SHA-256 |
|---|---|
| Application | 069be5a6f84bcd72ca3a3ab5614343fbad3c9c23fe0c2241df64b11b55788dce |
| Signed bundle | 23f68b9965f1d45b8061bc7dde427171a95d429650c5955d5979349d29557e78 |
| COM3 boot 1 | 2cad6fc8781718768b00f34b3647d8de35a253f55eafdadaa499c66edac8d343 |
| COM3 boot 2 | abe873514b354bb74439fb3d74b4af17694f06230139cc4027ff0a2956838557 |
| COM3 boot 3 | df59ce40e059f0bbb174c75410be45a0549df5129cf4b0d5bb1eeea726daa3ee |
