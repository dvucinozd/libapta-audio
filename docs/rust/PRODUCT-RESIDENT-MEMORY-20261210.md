# Ruzina resident memory and LIBAPTA traceback

10 December 2026. This review uses the existing Ruzina s291 serial capture
for JC1060 rev103 and the frozen CS-02 graph. The Ruzina status records s292
as the installed image. Windows and WSL exposed no serial port during this
review. Physical repeat measurements on s292 remain pending.

## Archived s291 observations

The local raw source is
`D:/BoardEvidence/JC1060-20261030-COM3/s291-review-f68993c/run-1.log`,
SHA-256 `21adfd5757d7472f2d9da3c6c46bb30736d423d844de622943fdd904981098ce`.
It contains one boot with app version `s291` and ELF prefix `6593bd29b`. The
archived ELF hashes to
`6593bd29b8ba592a9b82a0b3d4d2f6fa6b1c2cb1248550fa796ffc393db6662f`.
The archived app hashes to
`1c8ceb505780a49df972b64b3804943247c58ba281f8adbfb1c4c360f6d61d82`,
matching its build manifest at Ruzina source
`f823260f9dd029fd4f3a0ac1ccb85ffc2d04ad0e`.

The table pairs each `engine_resources` row with the immediately following
`deck_engine_stats` row. The low two flag bits mean loaded and playing.
Values are bytes. These asynchronous logger samples describe the deployed
firmware under the recorded workload. They do not quantify DMA capacity or an
allowance reserved specifically for analysis.

| Deck state | Samples | Free PSRAM, min–max | Largest PSRAM block | Free internal | Largest internal block |
|---|---:|---:|---:|---:|---:|
| Both unloaded | 22 | 13,210,172–13,211,976 | 12,845,056 | 140,828 | 69,632 |
| One loaded, stopped | 1 | 13,167,436 | 12,845,056 | 140,828 | 69,632 |
| Both loaded, stopped | 22 | 13,112,292–13,134,752 | 12,845,056 | 140,828 | 69,632 |
| One playing, both loaded | 1 | 13,114,120 | 12,845,056 | 140,828 | 69,632 |
| Both playing | 5 | 13,134,752 | 12,845,056 | 140,828 | 69,632 |

One additional tagged resource row lacks an adjacent deck-state row. Across
the capture the largest PSRAM block is 12,845,056 B. The global reported low
water marks are 12,838,816 B PSRAM and 134,496 B internal. The s292 app and ELF
were rehashed locally. Its archived app matches the manifest
`0efeee7303576535b5b6d8ead7e45ad4c8f9cd7090b940dbdf62933b57812a75`.
No matching s292 serial memory capture was found in the board evidence.

See the [s291 run notes](https://github.com/dvucinozd/Ruzina/blob/3d2fbadb5fa0d799aaffc0d3fa9033ff00faaba6/docs/reviews/2026-12-09-cue-durability.md)
and [legacy logger](https://github.com/dvucinozd/Ruzina/blob/3d2fbadb5fa0d799aaffc0d3fa9033ff00faaba6/firmware-idf/legacy-jc1060/main/uac_driver.inc#L334).

## Memory decision

The current 30,000-row HMM trace payload alone is **16,575,840 B**. It exceeds
the smallest observed free PSRAM with both decks loaded and stopped by
**3,463,548 B**, even if its arrays can occupy separate blocks. The current
layout cannot be admitted in that observed scenario. The first resident
measurement on s292 should collect these same counters with current
media/deck flags, add DMA availability, and retain an explicit audio reserve.
An isolated kernel image cannot supply the resident budget.

The 4/4 graph pointer asset
`fbf8c5332a7be2b0db31526b9506766d9aa7caf74683b75d2750bfaab0bc9a67`
has 11,220 states. Exactly 10,956 have one predecessor. The remaining 264
have at most 40. An exact traceback storage candidate can keep a reachability
bit for single-predecessor states and a local edge index for each branching
state, with an explicit unreachable sentinel. A dense u16 branch-slot lookup
costs 22,440 B. Score vectors and checkpoints keep their current f64 values.

| Trace storage for 30,000 rows | Bytes with lookup | Conditional overlap without weights | Conditional overlap with weights |
|---|---:|---:|---:|
| Current u16 parent per state, block 256 | 16,575,840 | 18,848,270 | 21,916,770 |
| Reachability and edge indices, block 256 | 11,280,392 | 13,552,822 | 16,621,322 |
| Reachability and edge indices, block 512 | 6,411,304 | 8,683,734 | 11,752,234 |

The candidate uses `ceil(states / 8) + branching_states` bytes per replay row.
The table uses the same simultaneous-owner assumptions as the
[route ledger](PRODUCT-ROUTE-DECISION-20261027.md). Packing alone at block 256
still exceeds the observed stopped-deck free PSRAM for that overlap. The
512-row option would need a changed storage contract and exact replay tests,
including ties, unreachable transitions, cancellation, and Q32 output parity.
Its figures omit still-unknown reserves and do not establish throughput.
Keep this option as a feasibility candidate while target throughput and
checkpoint rights/provenance remain open.
