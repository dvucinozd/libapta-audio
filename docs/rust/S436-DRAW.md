# S436 P4 preview draw timing

One diagnostic COM3 matrix on S433 scheduling. Neither experimental
wake enabled. Same [S435](S435-PLAY.md) tracks, synthetic loads,
read probe and S341 DSP. Test whether Slint accounts for more of
the clearing frame than draw_mini. Require unchanged hashes, four
draws below 52 s, 13 music PLAY stops, owner and panel below 50 ms
each, no workload packet growth, watchdog or underruns. Profile only.

## Measurements

| Music PLAY duration in us | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Work stop | 101 | 1313 | 6210 |
| Media release | 4843 | 9200 | 34780 |
| PLAY to state sample | 299 | 9052 | 15834 |
| Updates from sample to gate | 725 | 868 | 1330 |
| Gate entry to renderer | 17 | 1216 | 4058 |
| Slint closure through draw return | 14940 | 16085 | 21117 |
| Deck 1 miniature | 4463 | 4530 | 4631 |
| Remaining frame work | 74 | 85 | 103 |
| Wait for refresh | 2889 | 8268 | 10207 |
| PLAY to panel | 31167 | 40119 | 46979 |

Work stop and media release overlap the screen intervals. Full update
time including work before sampling had median 1172 us. Deck 2 needed
no miniature redraw in these frames. Per-column medians do not add.

Slint exceeded the miniature on 13/13 clears. Within Slint the median
preparation, line drawing, copying and flush times were 6479, 1648,
6996 and 0 us. Preparation plus copying totaled 83.35% of summed
Slint time. Copy includes waiting for previous blocks. These elapsed
times do not isolate CPU use. The slowest Slint call spanned 34 rows,
so vertical extent alone is not a useful proxy for cost.

The longest PLAY clear had already spent 15834 us reaching the state
sample. It then used 1205 us in updates, 1958 us through gate entry
to rendering, 16587 us in Slint, 4536 us in draw_mini, 79 us in other
frame work and 6780 us awaiting refresh. Margin 3021 us. No optical
or listening qualification. Next test an opt-in localized redraw of
the provisional BPM and waveform, preserving both real refresh and
the next normal frame. Check for stale pixels and delayed transport.

| WAV | BPM | Beats | Panel seconds |
|---|---:|---:|---:|
| 01 | 136.98 | 1369 | 50.755880 |
| 02 | 123.10 | 0 | 51.488070, 51.447014 |
| 03 | 126.00 | 1260 | 50.622719 |

Native 3/4 fixture after RAM-only omission of imported analysis
drew 1200 unnumbered beats at 120 BPM in 32.584363 s. Both additional
click cancellations cleared in under 45 ms. Imported 4/4 preserved.
176 mixer samples including 242.138 s control. Five USB skips before
the workload, no further skips through the controls. No mixer underruns
or watchdog. Restoration traffic is excluded from playback scoring.

## Evidence and recovery

Clean firmware bb05275497d8028865d6bef8b5e1dd0985841a3d.
Companion verifier 8b2dcf26fb33cdba161afa528fa45a1fafdac884.
Target Clippy clean, 234 host tests passed with one manual benchmark
ignored. 14 verifier tests passed. S435 report reproduced byte for byte.

Primary verify_usb_soak.py --single --cohort s436-apta-draw returns
exit 1 for restoration unconfirmed and S312 return or devices only.
Wi-Fi disconnected during the first return. COM3 logged an abort.
After a reset the separate capture matched the candidate build and
same signed s312 bundle. OTA completed and COM3 confirmed s312 in
ota_0 with keep ESP_OK. Web Remote confirmed the original Dec 15
2026 02:37:31 build, both media ready, controller and idle decks.
This is a recovered return, not an uninterrupted trial.

| Artifact | SHA-256 |
|---|---|
| Application | b9c1d2a99dae9b2142fc1ea1e07a603129458cfbb0741dc793b80f7785cf6b9f |
| Signed bundle | 55c85d0be947c6d8fa680dd007b06ed0248e5252329f8620a95f8d9c7ed4ba89 |
| COM3 matrix | fc65e265b29a825a6fd36204683c01d273f3c27ef4e7ca567c16cf86b4884507 |
| COM3 recovery | ee6150095c3922998e021a17703184ff0c524e1300faa8480cd9da154796c962 |
