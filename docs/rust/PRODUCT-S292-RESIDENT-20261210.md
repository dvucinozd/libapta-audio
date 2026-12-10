# JC1060 s292 resident memory and audio observation

10 December 2026. COM3 enumerated as ESP USB Serial/JTAG and reported the
USB serial recorded for the rev103 JC1060 in the
[arrival checkpoint](PRODUCT-BOARD-ARRIVAL-20261031.md). Two passive serial
windows at 115200 baud lasted 100 and 20 seconds. The owner loaded both decks,
waited, played both, and stopped them. The Web Remote reported `s292`,
`ota_1`, build time `Dec 9 2026 22:55:56` and both USB media ready.
Monotonic uptime and the same audio generation link the sampled windows.
The installed app was identified by runtime metadata. The archived app
SHA-256 `0efeee7303576535b5b6d8ead7e45ad4c8f9cd7090b940dbdf62933b57812a75`
is the retained build identity. This run used passive serial and HTTP GET.

The raw capture SHA-256 values are
`754664f35541eb1ee4635ea9c7ddb89d7bca3cf2d1ae54f612bad26fe6827a11`
and `72cf5eba73a2604d74316f824a50ec6ea372f409e7a4343718d228ca57030552`.
Raw bytes, receive offsets, runtime identity and aggregate JSON are retained
locally under `outputs/s292-resident-com3-20261210-082055/` outside Git.

## Physical observations

The logger groups resource, audio and deck state rows from the same
report. Memory values are bytes. The last three stopped samples follow a gap
between capture windows.

| Reported deck state | Samples | Free PSRAM, min–max | Largest PSRAM block | Free internal, min–max | Largest internal block |
|---|---:|---:|---:|---:|---:|
| Both unloaded | 8 | 13,191,936–13,191,952 | 12,582,912 | 144,780–145,224 | 67,584 |
| Both loaded and stopped | 6 | 12,897,992 | 12,582,912 | 144,568–144,992 | 67,584 |
| Both playing | 5 | 12,897,992 | 12,582,912 | 144,568 | 67,584 |

Both playing positions advanced by 24 s across consecutive snapshots
on the first window. Both sources reported 44.1 kHz. Deck underruns,
USB isochronous errors, packet errors and submit errors were zero in
all snapshots. The cumulative callback maximum rose to **4,219 µs**
during load before PLAY and stayed there through playback and the
stopped follow-up. At transfer 29,000, one callback was above 3 ms, none
were at or above 6 ms and there were zero refill failures. The lowest
reported values were 12,691,212 B PSRAM and 139,632 B internal RAM.
This sample has no DMA budget or separate listening verdict.

## Traceback decision and host implementation

The existing 4/4 trace payload for 30,000 rows is 16,575,840 B. It exceeds the
observed total free PSRAM with both decks loaded by **3,677,848 B**.
The reachability and edge-index layout with a 256-row block also exceeds the
observed free space in the route ledger's simultaneous-owner scenario,
even with the weights released. The 512-row block is the candidate to carry
forward. Its allocated trace payload is **6,411,304 B**. Under the existing
owner assumptions with weights retained, total known overlap is 11,752,234 B,
leaving **1,145,758 B** before unmodeled residents, allocator costs and reserve.
Treat this as a feasibility calculation. The active audio callback already
used 4,219 µs in the observed workload.

The host workspace now offers explicit `allocate_packed_trace` alongside the
existing constructor. It stores one reachability bit for single-predecessor
states and an incoming edge ordinal for branching states, with a sentinel
for an unreachable state. Forward score precision, arithmetic, tie order,
checkpoint verification and cooperative cancellation retain their existing
semantics. Tests compare score bits and every path entry at 30,000 rows
against the existing 256-row workspace, and partial blocks against an
independent monolithic reference. The host checks also cover ties,
cancellation in each phase, workspace reuse and unavailable paths.

Next measure the actual target compute and concurrent-owner budget before
enabling this path in firmware. Measure callback tail latency, underruns,
PSRAM/internal/DMA free and largest blocks, and memory reclaimed on PLAY.
The target needs an explicit reserve before admitting a job. Musical accuracy,
checkpoint rights/provenance and the 5 s / 60 s / 50 ms product deadlines
remain separate open gates.
