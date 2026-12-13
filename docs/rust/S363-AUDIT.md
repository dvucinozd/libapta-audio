# S363 • S341 control replay and reference audit

## P0 • Frozen development control

The baseline is the S341 traced Linux WAV harness with Rust DSP at
`14c2acf137a8c709ce04889b00d5b105d0230afa`. The library handoff before
this audit was `d9006738e97a8ee2e46231401d6b9ee834f2dfed`. The companion
ruzina-apta revision was `05927a0c508ae174faeec6fb0b4ef05b589a0e6b`.
The historical signed S341 diagnostic bundle has SHA-256
`2f654488038691506fa2a1f9cd74a3670fa543ba51fa3095040f1f165ae3f986`.
No board operation or release change.

[Control manifest](../../tools/apta_s341.sha256) binds the executable,
input inventories, archived deliveries and scores. Preserve the private
archives, including the traced binary. The manifest alone cannot rebuild
the harness. The suite reads the spent development sets only. Do not
substitute reserved acceptance material or refresh hashes on a mismatch.

Run from the checkout in WSL with FFmpeg and the existing NumPy environment.
Use a fresh private destination outside the checkout.

```bash
base="$HOME/.local/share/libapta-audio/rust-rewrite"
source "$base/neural-reference-20261022/venv/bin/activate"
bash tools/apta_s341_suite.sh "$base" /mnt/d/AI/LIBAPTA/outputs \
  "$HOME/apta-dev/dj-final/frozen-labels.csv" "$(mktemp -d)/run"
```

The [suite](../../tools/apta_s341_suite.sh) checks the targeted tests,
replays audio and runs the reference, origin and summary checks.
One worker per stage, 3 GiB virtual limit, 90 seconds per analyzer or
decode invocation. During development the stages ran separately, with
overlap. The first audit stopped on NumPy array truth evaluation in
the bar scorer. After converting the input to a list, rerun from zero.
Per-recording outputs stay private. A failure invalidates the run.
For exact-output regression only, the replay script accepts an optional
compatible WAV harness via `--binary`. Its first discrepancy stops replay.
A changed musical candidate requires separate paired scoring.

| Inputs | P0 check | S341 evidence |
|---|---|---|
| 740 short inputs in four groups | Recreate samples, verify PCM and exact delivery | 253 passing grids and 325 abstentions in locked scores |
| 10 bench WAVs | Exact full receipt and final lines for 30 prefixes | Eight music files have 8 correct rates and 5 passing grids |
| Eight of the same WAVs | Exact full, prefix, middle and end outputs | 80 overlapping checks including 48 interior/end extracts |
| 59 eligible DJ songs | Verify source and exact delivery, rescore tempo and one anchor | 54 correct BPMs, 50 grids, 15 meters, 3 aligned bar anchors |
| 119 full S356 songs | Verify source, decoded PCM and exact delivery, rescore DAT | 58/61 BPM, 43/52 grids, 8/20 joint |

The bench rows overlap. Six synthetic prefixes have only final-line
comparisons. Short and bench quality counts use locked scores, while
the DJ and S356 comparisons read reference labels again. Historical
ablation outputs are outside the S341 baseline. Keep the five original
waveform mismatches excluded. No new accuracy claim on unseen music.

## P1 • Reference checks

All 119 original DAT and EXT hashes matched. The DAT file name,
waveform match gates, sequential four-beat numbering, constant recorded
tempo, coverage and ordering passed. PQT2 count, first and last tuples
agreed with PQTZ. These tags share an exporter. A line fitted to each
DAT beat sequence had a worst residual below 0.711 ms. Extrapolating
the rounded centi-BPM alone differed by up to 19.893 ms. Use recorded
timestamps for timing. These regular grids cannot establish whether the
performance itself drifts or whether beat one was annotated correctly.

[Pulse diagnostics](../../tools/apta_s341_audit.py) compare positive log
spectral flux on mono PCM at 48 kHz using 40 ms Hann windows, 10 ms hops
and local peaks within 40 ms. Broad energy excludes DC. Low bins cover
25–125 Hz. This diagnostic is separate from the Rust onset function.
[Oracle translation](../../tools/apta_s341_report.py) uses a common
index offset and the median signed residual to actual DAT timestamps.
Eight of nine failures would pass with a label-derived translation.
This bounds the timing problem and cannot be used for prediction.

### Exploratory clock sensitivity

After observing lags on the disputed songs, repeat on all 52 grids.
[Origin probe](../../tools/apta_s341_origin.py) compares PWV3 height
with square root of stereo RMS at 150 Hz in each quarter over ±200 ms.
Shift the prediction by the rounded median lag across quarters for
diagnosis only. The lag estimate uses waveform data without beat labels.
A positive lag means the stored waveform trails decoded PCM.
PWV3 feature latency, encoder delay and decoder trimming remain
confounded. No original timestamps or verdicts were changed.

Four failures became passes with waveform lags of 27–53 ms.
All 43 original passes survived. Joint passes stayed at eight.
Four remaining failures have large offsets of roughly 0.39–0.48
beat periods before adjustment. These are competing phase candidates.
One remaining rate differs by about 0.21 BPM from the fitted DAT rate
and accumulates 526 ms of error, more than one beat. Constant
translation fails there despite a passing BPM tolerance.
The unchanged baseline remains 43/52. The sensitivity result 47/52
is retrospective and has no deployment status.

### First beat of the bar

On the 17 passing grids with meter, all nine missed bars recover F1 1.0
by rotating the ordinal alone. Six require choosing predicted phase 3
as the first beat, two phase 1 and one phase 2. A global rotation would
break eight existing successes. Three other meter outputs have failing
grids and are excluded from this comparison.

The largest mean broadband attack occurred at the predicted first beat
on eight of nine disputed bars and only one of eight correct controls.
The strongest low band agreed with the reference on four of nine
disputes and seven of eight controls. It would also break a correct
case. The Rust meter_phase function rewards relative attack strength.
This is consistent with selecting an accented beat at the wrong ordinal.
Neither cue independently establishes bar position. All references
number four beats, so 3/4 discrimination remains open.

## Decision and next gate

Keep S341 unchanged. Check time origin first with known sample-indexed
impulses and matched WAV/MP3 exports through the same analysis chain.
Then independently mark beats and bar starts on disputed recordings
and blinded controls before inspecting predictions. Reconcile conflicting
annotations explicitly. Preserve both the original and adjudicated
scores. Avoid tuning translation, tempo or accent thresholds on this set.

Local WSL archive s363-20261213 holds the original protocol, follow-up,
logs, case diagnostics and report. SHA-256 digests follow.

| File | Digest |
|---|---|
| protocol.md | 17952d81b29f5566402fbae923f889adbb4e68b199b0f780a2c492253492ca49 |
| followup.md | 3bfbc6453e0bccbbd6e90d5976213fea7c31c6ab68bf9c60ac6525941f2e9195 |
| cases.json | 47500eacda7f63b795a2487026aa2bd2502d979f51d14d5722a5e8c13ef730da |
| origin-all.log | ae78c751d78acd4cb3bd886ba4652d448938e78aa1ed550ab64ef15ce72dcc37 |
| report.txt | a298baf0eaf5efa370bc1a890e843e652f178cf42e3765f4bb7fd265993bb27c |
