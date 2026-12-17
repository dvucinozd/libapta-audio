# S437 P4 local preview clear

Single COM3 diagnostic boot on 2026-12-17. Repeat the [S436](S436-DRAW.md)
schedule with only the local clear enabled in addition. Same S341 DSP,
no wake. Target all 13 music PLAY panel receipts below 35 ms, work,
owner and panel below 50 ms, unchanged fingerprints, final music
draws below 52 s and no workload errors. No release change.

| Music PLAY in microseconds | Min | Median | Max |
|---|---:|---:|---:|
| Work stop | 39 | 508 | 8632 |
| Media release | 213 | 8834 | 37902 |
| PLAY to sample | 1431 | 6429 | 16012 |
| Sample to gate | 318 | 823 | 1141 |
| Gate wait and setup | 24 | 32 | 1839 |
| Label clear with readback | 80 | 100 | 145 |
| Deck 1 miniature | 4087 | 4183 | 4738 |
| Remaining frame | 69 | 78 | 100 |
| Refresh wait | 7759 | 9045 | 9627 |
| PLAY to panel | 16029 | 21175 | 31020 |

Maximum panel time fell from 46979 to 31020 us. Median fell from
40119 to 21175 us. The slowest panel receipt was during frequency
search. The longest release was during fold, up from 34780 us on
S436. Work stop also increased from 6210 us maximum. These intervals
overlap. One run cannot establish a scheduling regression or stability.
Transport advanced on every cancellation, with no late result.

| WAV | BPM | Beats | Panel seconds |
|---|---:|---:|---:|
| 01 | 136.98 | 1369 | 50.624287 |
| 02 | 123.10 | 0 | 51.289239, 51.555875 |
| 03 | 126.00 | 1260 | 50.719737 |

Deck 2 played during music analysis. Unchanged fingerprints. One
USB skip before the matrix, no increase through 241674 ms playback
control. No watchdog or underrun. Synthetic PLAY receipts 16503
and 18425 us, maximum USB return 9304 us. The isolated 3/4 control
gave 120.00 BPM, 1200 beats, hash 65464289, no meter, 32.448108 s.
Imported 4/4 protected. Ruzina s312 restored on first attempt.
COM3 confirmed ota_0 keep ESP_OK. Web Remote confirmed Dec 15 2026
02:37:31, both media ready, controller present and decks idle.

All 15 clear receipts confirmed a black label buffer after flush,
full miniature redraw without provisional input, zero Slint scene work
and a real refresh. No optical, full pixel reference or listening test.
S438 should time the next normal frame, check both decks and page
transitions against clean redraws, and repeat across boots before
promotion. Watch release latency and the 444125 us final draw margin.

## Evidence

Companion source 147c3e670e7c893bc5b08052d2aa0553f0f1f393,
verifier 05f553b61ae65c7619690e17066f585910120db0.
Target Clippy passed. 234 host tests passed, one manual benchmark
ignored. 15 verifier tests passed. S436 report matched byte for byte.
verify_usb_soak.py --single --cohort s437-apta-clear exited 0.

| Artifact | SHA-256 |
|---|---|
| Application | e0a7d371819face861192590a3eb773260549d1ed08932350f7da1c3bb4573bb |
| Signed bundle | 446121e9bbc73ca567a3cd33e51784394329201e989b834320767bce5b5bfc1d |
| COM3 | 9a6519272407a3861484a707d97a6a9adb0e49b841b44a9a7059dc994c1bf229 |
