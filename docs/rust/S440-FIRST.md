# S440 first panel interrupt after drawing

**Timing evidence complete. Overall qualification failed.** Repeat
the [S439](S439-DEFER.md) schedule on three independent COM3 boots.
Signed Ruzina s312 restored after each run, ota_0 keep ESP_OK, original
Dec 15 2026 02:37:31 build, both media ready, controller present and
both decks idle. No default, DSP, priority or pacing changes.

## Screen results

All times in ms relative to accepted PLAY except the last column.
The first interrupt follows completion of the ordinary screen task.
The paced receipt includes the existing slow-frame waits.

| Layout | N | Worst clear | First interrupt min / median / max | Worst paced receipt | Median extra wait |
|---|---:|---:|---:|---:|---:|
| Unchanged | 12 | 30.436 | 47.907 / 54.835 / 62.963 | 63.262 | 0.202 |
| Enter Library | 6 | 28.701 | 113.536 / 118.502 / 126.807 | 159.695 | 32.888 |
| Return to Overview | 6 | 29.812 | 99.961 / 103.074 / 111.834 | 144.943 | 33.180 |

All 12 transitions recorded three callbacks by the paced receipt,
all 12 stable cases one. Median Slint time 80.312 ms entering Library
and 62.524 ms leaving. Keep the two protective waits. They occur
after drawing. Removing them would not advance the first interrupt
for the completed frame.

Screen removal reports were held until after both receipts. Verbose
Slint logs were skipped on the measured destination. Hash sampling
of the visible miniature still occurs before replacement. The ISR
timestamp is a panel callback, not an optical visibility measurement.
Do not attribute the entire difference from S439 to rendering speed.

All 24 local clears passed 35 ms. Worst media release 16.928 ms,
maximum measured deck 1 work stop 6.646 ms. Deck 2 used Web Remote
PLAY after BPM with no worker stop probe. All clear and destination
labels, visible and destination hashes, redraws and release ordering
passed. No stale publication. Superseding input, interrupted transitions,
listening and physical touch latency remain unqualified.

## Full tracks and audio

| Boot | WAV | BPM | Beats | Panel s | Packet errors before / after | Mixer samples |
|---|---|---:|---:|---:|---:|---:|
| 1 | 02 | 123.10 | 0 | 52.149179 | 4 / 4 | 39 |
| 2 | 01 | 136.98 | 1369 | 51.475188 | 0 / 1 | 39 |
| 3 | 03 | 126.00 | 1260 | 51.336616 | 1 / 1 | 39 |

All fingerprints unchanged and below the 60 s product limit. The
52 s development target failed on 02. Compared with S439, its full
time rose 599178 us. End of input moved later by 540980 us and the
remaining work rose 58198 us. Accumulated reads rose 439849 us and
PCM fell 267181 us. Read and compute overlap. All three loads reached
EOF later than S439 by 235 to 541 ms. A single pair per track cannot
establish whether ISR instrumentation, build layout or device variation
caused the change.

One skipped USB packet in boot 2, transfer 19003 packet 0 status 6,
callback gap 5045 us and recorded fill 2209 us. Last clean sample at
19001 transfers had deck 2 position 74.010 s. Load 3 began near
69.618 s and PCM PLAY followed its load clock by 4.396 s. This places
the skip near that transition by transport estimate only. No exact
fault timestamp or proven link to Slint. No watchdog or mixer underrun.

## S441

Keep S439 behavior opt-in. Timestamp any UAC skip on the same clock
as PLAY and capture the nearby DMA and fill observations without
printing in the callback. Compare repeated WAV 02 scans with panel
tracing off and on, keeping workload and other instrumentation fixed.
Retain failed runs and the 52 s target. Restore s312 after each cycle.

## Evidence

Companion source b540e953eee60083d6d68d0db831cc9ec9406399,
verifier 06a8d2a34a23d38b1957f22e069cb816744f43c7.
Target Clippy passed for the matrix and three earlier configurations.
234 host tests passed, one manual benchmark ignored. 21 verifier tests
passed. S438 and S439 reports reproduced byte for byte.
verify_follow.py --first-refresh exited 1 for the deadline and
workload audio counters. No missing or overwritten panel samples.

| Artifact | SHA-256 |
|---|---|
| Application | ddadab4c9d65d23b0f643f49f439d44f2c41ed5e747f540e82180eb9388c4601 |
| Signed bundle | 9a322cc0d7b6e2ce3ee57a23008ba359a1212aa90129be64d23f861dbfd12521 |
| COM3 boot 1 | ecc4cf9092c955a794b6f68b1cbf0fe3712cc260a8ec85e38e16d9e18e4b2b9c |
| COM3 boot 2 | ade968b007aa3afd284b0bd47e096a77b1e554d028b5bfbdc95476d2c1d77ecb |
| COM3 boot 3 | 50c5d814200af24bd7933d0d985cae832314a3078565345c23d2aad9db384bc8 |
