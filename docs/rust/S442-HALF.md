# S442 aligned half-block handoff

Rejected on COM3. The 64 KiB handoff ran once across five enabled
WAV 02 scans. Keep the original 128 KiB path. Production defaults
and audio priorities are unchanged.

One diagnostic boot on COM3. The four matched pairs follow
[S441](S441-CLOCK.md) with the display callback clock disabled
for every full scan. WAV 01 and 03 participated only in PLAY checks.
The first scan was separate. All nine draws met 52 s and 60 s,
with a minimum margin of 327.969 ms to the tighter threshold.
The zero-beat hash remained 2166136261.

At the aligned midpoint enqueue 64 KiB only if exactly that much is
buffered and no earlier block remains outstanding. The owner collects
returns before reading, so a return during the second read cannot
qualify that midpoint. The counter measures successful early submissions.
It cannot distinguish a busy worker from an uncollected return.

Every full load had 5498 reads, 172800000 PCM bytes and 123.10 BPM
without grid. Event 179 reports the policy, 180 the number of splits.
Event 129 equalled 1301 plus splits. Initial load 1 took 51.535217 s
with zero splits. Deck 2 played during all full scans.

| Loads | Control s | Enabled s | Splits | Enabled minus control EOF ms | Panel ms |
|---|---:|---:|---:|---:|---:|
| 6, 7 | 51.376307 | 51.282175 | 1 | -96.776 | -94.132 |
| 8, 9 | 51.452356 | 51.542653 | 0 | +107.076 | +90.297 |
| 10, 11 | 51.376357 | 51.493679 | 0 | +101.227 | +117.322 |
| 12, 13 | 51.672031 | 51.534603 | 0 | -112.899 | -137.428 |

Median paired EOF increased 2.2255 ms. Panel fell 1.9175 ms.
Three pairs had identical block schedules. No demonstrated gain.
All eight PLAY cases cleared locally within 27.976 ms. Maximum
owner release 21.696 ms versus S441 12.651 ms. Maximum measured
deck 1 remaining work 4.172 ms. No late result or watchdog.

USB packet errors reached 3 before playback at transfer 5138 and
stayed there across the workload. All 114 mixer samples had zero
underruns. During stopped restore 1819 more packet errors were
counted (102 retained, 1717 overflow). Signed Ruzina s312 booted
in ota_0 with keep ESP_OK, both media ready and both decks idle.

## S443 recommendation

Profile the standard path before changing the scheduler again.
At block boundaries count completed but uncollected returns separately
from outstanding PCM work. Measure time waiting for a spare buffer and
time the worker waits for input. On the first scan, 35.612 s of reads
and 38.207 s of PCM overlapped by 30.936 s. Their totals alone cannot
identify which wait dominates. Keep audio priority and measure PLAY
release again. One boot cannot explain the higher owner maximum.
Keep the USB completion clock and restore Ruzina s312 after testing.

## Reproduction

ruzina-apta source 7cd0c8b2643f1ce83ee96fe49cd350c145ecbee1
and verifier fffbf4c73416791c965215db2fa1ade4cd23ad3f.
Target Clippy passed. Host tests 234 passed, one ignored.
28 verifier tests passed. S440 and S441 reports reproduced byte for byte.
verify_clock.py --half exited 1 for four inactive candidate scans and
the median EOF increase. The reference build restored was Dec 15 2026
02:37:31 with Pioneer DDJ-FLX4 present.

Application SHA-256 3a285c8a78a860cc7151fdc6db5348e7c726d6ba714c4298b2c55b042048f9ea
Signed bundle SHA-256 f6e883909248d2e58005bcd49e1178635d406a41ff9319ea5b6ef684cd9d590e
COM3 SHA-256 d37479f357528c7edf2a1a40aacf39f1f053972c0ca5f1c41c458e7d58644e43
