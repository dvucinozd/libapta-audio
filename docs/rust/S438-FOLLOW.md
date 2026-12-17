# S438 PLAY across Overview and Library

**Failed transition deadline.** Keep [S437](S437-CLEAR.md) opt-in.
Three independent COM3 boots of one diagnostic image. Signed Ruzina
s312 restored and kept in ota_0 after each run. Original Dec 15 2026
02:37:31 build, both media ready, controller present and decks idle.

One full music draw per boot and four cancellations on each deck with
the opposite deck playing. On deck 1 trigger PLAY in a USB read, PCM,
normalization and correlation. On deck 2 use Web Remote after preview
BPM. The fixture injects the page change on the removal frame. This
tests a simultaneous collision, not its frequency in normal use.
Different worker phases and tabs are paired. Timing attribution uses
the measured scene span rather than a comparison of worker phases.

| Layout | N | Panel min / median / max ms | Max release ms | Max next refresh from PLAY ms |
|---|---:|---:|---:|---:|
| Unchanged | 12 | 15.244 / 22.007 / 30.481 | 16.697 | 79.774 |
| Enter Library | 6 | 96.940 / 104.703 / 109.208 | 96.259 | 158.176 |
| Return to Overview | 6 | 88.520 / 91.552 / 94.377 | 42.693 | 143.166 |

Local clears met 35 ms. The next ordinary refresh followed 49.185 to
49.509 ms later, including diagnostic work. All 12 layout changes
missed 50 ms. Slint rendered 600 rows each time. Rendering alone took
76.892 to 82.587 ms on entry and 62.073 to 62.818 ms on return.
Three releases exceeded 50 ms on entry. In boot 3 deck 1 PCM stopped
at 0.240 ms, Slint ran from 8.303 to 90.516 ms, release came at
96.259 ms and panel at 102.944 ms. This is consistent with screen
preemption. No direct scheduler trace. Maximum measured work stop
9.433 ms on deck 1. Deck 2 has release and refresh evidence only.

All 24 label readbacks were black across the three sampled frames.
All 24 miniature hashes agreed across removal, the next frame and a
forced redraw with the same painter. No stale publication. Transport
advanced. No optical, touch latency or listening qualification.

| Boot | WAV | BPM | Beats | Panel s | Initial packet errors | Mixer samples |
|---|---|---:|---:|---:|---:|---:|
| 1 | 02 | 123.10 | 0 | 50.907109 | 2 | 39 |
| 2 | 01 | 136.98 | 1369 | 50.412853 | 0 | 38 |
| 3 | 03 | 126.00 | 1260 | 50.129506 | 1 | 38 |

All three fingerprints matched. No increase in USB errors during
the measured workload, no underrun or watchdog. This shorter layout
matrix does not replace the complete S437 worker schedule.

## S439

Clear the old visible deck surfaces and wait for actual refresh before
starting the expensive destination scene. Preserve the requested tab,
including subsequent input. Respect cover and track identity changes.
Measure release separately and leave time for the owner before heavy
rendering. Check both the old clear and the requested page with correct
miniatures. Repeat the same matrix and restore s312 after every run.

## Reproduction

Companion source d603b3883e7411497143fb9900e218fd981f1bd0 and
verifier b072c60f7d18397d8f14a7a7933d3db9f2f9b0ba.
Target Clippy passed, 234 host tests passed, one manual benchmark
ignored. 18 verifier tests passed. verify_follow.py on three private
numbered captures exited 1 for 12 panel and three release violations.

| Artifact | SHA-256 |
|---|---|
| Application | 1a7e62a33ab867acaa18acac49bd29fcc5c10e1d2f2924003ff151b6b24212f3 |
| Signed bundle | 97ca9d30a976b738c4727f62c71a6847669aa6591a0b0d849756746e0a013070 |
| COM3 boot 1 | e8856fea97cc98d324ca18fcecbba60f219bc8ebce4dd51bf6e55839c2ce8aeb |
| COM3 boot 2 | fa2831b5de8c929cc3ca140e3722ae350b29f03cee0ea00db4d01057fb839ed8 |
| COM3 boot 3 | 0fb0f4ef70ca437775ed74a8c2ba86596e8cf5c613283c2e0ff1494d8430d125 |
