# S441 panel ISR crossover and USB completion clock

**Development gate failed on the initial control.** One COM3 boot,
one signed diagnostic image. The first WAV 02 full draw took 52.053736 s,
including 48.333479 s to EOF. All nine full results matched 123.10 BPM
without grid, hash 2166136261, 172800000 PCM bytes. All met 60 s.

Repeat [S440](S440-FIRST.md) boot 1, adding a separate block of eight
WAV 02 loads on deck 1 after the four deck 1 cancellations. Restart
the same background on deck 2 before this block. Only timestamp
collection in the panel interrupt changes. The UI, audio pacing,
USB fault capture and firmware image stay fixed. All four off scans
logged zero sequence growth. On scans logged 3130 to 3155 callbacks.

| Pair | Order | Off s | On s | On minus off ms |
|---|---|---:|---:|---:|
| 1 | Off then on | 51.432419 | 51.547111 | +114.692 |
| 2 | On then off | 51.487366 | 51.877212 | +389.846 |
| 3 | On then off | 51.654245 | 51.947423 | +293.178 |
| 4 | Off then on | 51.886866 | 51.551586 | -335.280 |

Median off 51.571 s and on 51.714 s. Median paired difference
+203.935 ms. The corresponding median paired differences to EOF
and after EOF were +179.284 and +13.152 ms. Medians do not add.
Four pairs on one boot with a sign reversal do not establish that
panel tracing caused the S440 miss. The slowest off scan had just
113.134 ms of headroom. Disabling tracing alone is not a robust fix.

## Cancellation and audio

Eight PLAY clears including simultaneous page transitions, maximum
27.704 ms. Maximum release 12.651 ms. Deck 1 maximum measured work
stop 3.997 ms. Deck 2 Web Remote tests have release and panel evidence
only. All eight first refresh and waveform checks passed. Maximum
destination callback 118.160 ms. No optical or listening qualification.

115 mixer samples, no underrun or watchdog. During workload the USB
ISO, packet and submission counters remained zero. No timestamped
workload fault was available to associate with PLAY. The historical
S440 skip has no precise clock record and cannot be reconstructed.

During the stopped return after OTA began, packet errors reached
1945. The bounded sampler retained 102 observations and reported 1843
overflow records. The first retained completion at 730628436 us was
12.725936 s after the last accepted test PLAY. These are callback times,
not the actual wire loss times. No OTA changes. Confirmed signed
Ruzina s312 in ota_0 with keep ESP_OK, Dec 15 2026 02:37:31, both
media ready, controller present and decks idle.

## S442

Leave the panel timestamp probe off for performance work. Compare
one bounded read/PCM scheduling change with the unchanged path, using
the same tracks, separate first-load results and repeated measurements.
Require extra margin before EOF without increasing release time or
USB errors. Keep the fault clock for recurrence and restore s312.

## Reproduction

Source 1ee803c499c3eb2557ac52c8189d2f6b8562c9d0 and verifier
96f6b467aecd29c84d5310e20655215c9f3db6f0 in ruzina-apta. Target
Clippy passed, 234 host tests passed, one manual benchmark ignored.
25 verifier tests passed. S440 report reproduced byte for byte.
verify_clock.py exited 1 solely for the initial 52 s deadline.

| Artifact | SHA-256 |
|---|---|
| Application | 4c2db433ed99a0b3790e9e45d2db30b732036a7fe5a2db08dc2a9337d85be9c7 |
| Signed bundle | 893feeddb91bc2b2add09071e6e046c896735abdd9a43b92569d5f5c8e32b814 |
| COM3 | 910a398231ec44c1d82232a83ac7f08d6e470305c226c3420649caacb82d030c |
