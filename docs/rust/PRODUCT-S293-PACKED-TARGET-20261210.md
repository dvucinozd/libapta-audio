# JC1060 packed HMM target trial

10 December 2026. Guition JC1060P470C_I_W_Y, ESP32-P4 rev103, COM3 at
115200 baud. This trial uses the existing Ruzina deck engine, FLX4 USB audio
and Slint UI. The benchmark input is the frozen generated HS-01 fixture
for 4/4, with 11,220 states, 30,000 observations and 512-row replay blocks.
The measurements cover the isolated decoder and concurrent playback.

## Build and input identity

| Item | Identity |
|---|---|
| Ruzina diagnostic source | `85f8f2a7e3d92828843d23c87e6a1c8efdf6420a` |
| Pinned LIBAPTA source | `3c3f5a4c8e7effbbf53d033f3b2a8d458b64094d` |
| Diagnostic version / slot | `s293-apta-trace` / `ota_0` |
| Diagnostic app SHA-256 | `094012ee51066a04e49cb2f9221504292d3d10e80392b7da9f3da985e68ef271` |
| Diagnostic ELF SHA-256 | `525d1e5be1a79455bc36d851e9b3dc4b11b06a00469bcc27760820265a7c2519` |
| Original s292 app SHA-256 | `0efeee7303576535b5b6d8ead7e45ad4c8f9cd7090b940dbdf62933b57812a75` |
| Host packed workspace | 6,411,304 B |
| Host packed work units | 2,423,036,579 |
| Host score bits | `c0f3c2042207eec0` |
| Host packed path SHA-256 | `fc49878a53a1a87d02e7954311ff240225e821238c9533ea65d24606ebe552ee` |

The signed diagnostic image is 4,726,096 B. Build options match the resident
deck engine baseline with the trace diagnostic added. The trial task runs
on core 1 at priority 1, starts after two consecutive both-playing logger
reports and yields periodically. It stops upon a deck leaving playback,
an increase in either deck underrun counter, a reserve breach or 60 s of
elapsed time. Its isolated allocation includes the graph and generated
densities as well as the packed workspace. A product analyzer has additional
simultaneous owners listed in the [resident memory ledger](PRODUCT-RESIDENT-MEMORY-20261210.md).

## Target result

**The packed allocation fit. The compute and audio timing results rule out
this decoder for the first native-analysis profile.**

The trial stopped with code 3 after **60.002190 s**. Setup took **397.593 ms**.
The task completed **28,680,192** scalar work units, approximately **481,000
units/s** excluding setup, while still in the forward pass. This was **1.18%**
of the complete host workload. The unchanged operation count needs about
**40.4 million units/s** to complete within 60 s even with the whole deadline
available to the decoder. The measured task published no final score or path.

| Resource during allocation and forward pass | Lowest free, B | Smallest reported largest block, B |
|---|---:|---:|
| PSRAM | 5,538,912 | 5,505,024 |
| Internal RAM | 131,600 | 55,296 |
| Internal DMA-capable RAM | 92,100 | 55,296 |
| Diagnostic task stack | 6,444 | — |

The table includes 118 allocated and periodic samples. Free PSRAM at the
allocation marker fell from **12,909,816 B** to **5,539,880 B** (a
**7,369,936 B** drop, including fixture and allocator costs), then returned
to **12,909,816 B** immediately after cancellation. Internal and DMA-capable
RAM overlap. The observed reserve applies to this isolated workload on this
image and unit.

Both deck positions advanced by **60.002 s** between the before and after
samples. Deck underrun counters remained **0/0**. In the diagnostic USB
generation, samples bracketing the trial advanced from 8,000 to 19,000
transfers. The two packet errors already counted before the trial stayed
at two. Isochronous, submit, recovery-prefill and refill-failure counters
showed no increases. The adjacent pre-trial report had no callbacks at
or above 6 ms. The count rose to **10** in the first report after start and
stayed there through the bracket. The reported callback maximum increased
from **3,478 µs** to **8,040 µs**. These measurements associate the callback
spikes with the diagnostic interval, which includes allocation, forward
steps and logging. The trace lacks per-component audio timing.

## Restoration and evidence

The board received the signed s292 app again through Web Remote with the
explicit older-build flag after the first restore request received HTTP 412.
COM3 reported version `s292`, the archived ELF prefix `091228493`, and
`ota keep slot=ota_1 result=ESP_OK`. Both decks were idle after boot. Web
Remote reported the FLX4 and both USB media ready. Serial reported zero
underruns and zero USB error counts in the idle post-boot samples. The
diagnostic image occupies the inactive `ota_0` slot.

The local evidence directory is `outputs/s292-packed-target-20261210-094640/`.

| COM3 capture | SHA-256 |
|---|---|
| Trial and original-image reference | `6c0bf445a61f7f25bda44e8b34d38bd2f829a89b4081bc1137d13c75b01e0dd2` |
| Restoration and boot confirmation | `b5f6816172f6fee69cf4ed89732837c7a6a0a8aa060ef074308b71cf86ebb079` |

## Development decision

Keep the packed implementation as the exact host reference. At the observed
throughput the device needs a substantial reduction in decoder work even
before PCM acquisition, feature extraction, two-meter scoring, or
publication. A future neural route needs its own registered work and
memory budgets and target audio timing evidence before it competes for
product integration time.

The `ruzina-apta-adapter` `owned-handoff` configuration passes an offline,
locked check for `riscv32imafc-unknown-none-elf`. All four release-mode
service tests pass on the existing
[progressive preview branch](https://github.com/dvucinozd/Ruzina/commit/c297032ac005ed5299806cbcb0686beddb9abee1).

Wire the bounded WAV prefix from the legacy media owner that services
the two USB sources to the provisional, source-relative
waveform/BPM display for the current load generation. Exercise PLAY,
replacement and stick removal across pending reads before enabling the
final grid and meter handoff. Preserve the first-result target of **5 s**,
the final target of **60 s**, and the cancellation target of **50 ms**.
Measure callback tails as well as underruns when running that path on the
target, and qualify the 600 s source path before claiming the full product
scope.
