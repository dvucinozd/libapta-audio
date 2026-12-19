# S446 host delivery audit, 2026-12-19

**Completed development audit.** [Original plan](S446-HANDOFF.md),
[aggregate results](S446-RESULTS.json). Library parent 3cce04e, consumer
ruzina-apta 257a2597, S341 DSP 14c2acf1. No algorithm, production default,
board or reserved acceptance changes. The two host binaries exercise
the consumer WAV reader and Delivery constructor with no imports, with
and without idf-apta-beat-only. Both banks are checked. This does not
exercise live transport, screen presentation or deadlines.

## What is delivered

No eligible tracks missing. The 59 DJ songs are the eligible portion
of 60 previously exposed recordings. S356 contributes 119 separately
decoded and PCM-verified recordings. The same 466 overview columns were
available in both modes for every song, with matching peak digests.
Each row below partitions one cohort. Every timing output also has a wave.

| Group and mode | Wave only | BPM without grid | Grid without meter | Numbered grid | Nothing |
| --- | ---: | ---: | ---: | ---: | ---: |
| DJ original | 5 | 4 | 35 | 15 | 0 |
| DJ beat-only | 5 | 4 | 50 | 0 | 0 |
| S356 original | 58 | 9 | 32 | 20 | 0 |
| S356 beat-only | 58 | 9 | 52 | 0 | 0 |

For each recording BPM, count, timestamps and per-beat tempo matched.
All 41670 DJ and 27669 S356 beats were retained. Native phases became
unknown. This suppressed 3213 and 2232 bar marks respectively.

## Reference matches

The [S429](S429-DJ.md) report reproduced byte for byte before the
comparison. BPM tolerance is 1%. Grid acceptance additionally requires
beat F1 at 70 ms of at least .80 whole and .70 in every quarter.
Numerator and downbeat are separate. Downbeat uses whole-song bar F1
at least .80. Joint additionally requires passing grid and numerator.
The last two metrics happened to agree here. See JSON for all counts.

| Original output | Matches / emitted | Matches / eligible | Failed | Missing |
| --- | ---: | ---: | ---: | ---: |
| DJ BPM | 54/54 | 54/59 | 0 | 5 |
| DJ grid | 45/50 | 45/59 | 5 | 9 |
| DJ numerator | 15/15 | 15/59 | 0 | 44 |
| DJ downbeat | 3/15 | 3/59 | 12 | 44 |
| S356 BPM | 58/61 | 58/119 | 3 | 58 |
| S356 grid | 43/52 | 43/119 | 9 | 67 |
| S356 numerator | 20/20 | 20/119 | 0 | 99 |
| S356 downbeat | 8/20 | 8/119 | 12 | 99 |

Beat-only leaves BPM and grid grades unchanged. It publishes zero native
meters or downbeats, so precision for those fields is undefined. It hides
11 matching and 24 failing downbeat assignments alongside 35 matching
numerators. Of those 24 failures, 18 were on passing grids. DJ uses a
single verified anchor and projected constant clock. S356 uses DAT timing
checked against EXT from the same exporter. Neither proves unseen accuracy.
All 14 grid failures had matching BPM. Treat them as disagreements, not
14 proven DSP errors. See [S370](S370-PHASE.md) for conflicting evidence.

## Control inventory and priorities

The 740 exposed S350 clips include 50 three-beat, 665 four-beat and 25
unknown references. No exact full PCM matches with these 178 distinct
songs. Clip overlap, performer independence and training overlap remain
unresolved. Both full-song reference sets use four-beat numbering.
The two known synthetic 120 BPM controls S296 and S301 were also replayed
separately using the S432 source hashes. Each retained 1200 beats.
300 correct 4/4 and 400 correct 3/4 marks were suppressed. These clicks
are regression checks. Independent real 3/4 and 4/4 controls still need
verified anchors, beat timestamps, source identity and split checks.

1. S447 should verify actual import combinations without the RAM override,
   including missing analysis, preserved cues, replacement, SYNC, Quantize
   and PLAY near EOF and commit. Verify s312 after every board cycle.
2. Keep beat-only enabled for native development. Before S448, separate
   pulse alignment disputes from first-beat numbering on passing grids.
   Carry forward S370 and S430. Require independent musical controls before
   promoting any numbering policy. Do not tune against these grades.
3. Address waveform-only coverage separately, especially S356. All three
   incorrect BPM deliveries there lacked grids. Preserve good outputs.
   Keep the S445F 52 s miss open. MP3/FLAC integration remains separate.

## Reproduction

WSL Ubuntu, rustc 1.95.0, existing S363 venv, FFmpeg and offline Cargo.
Use the companion checkout at /mnt/d/AI/ruzina-apta. Run in a new private
directory with absolute tools and audio paths. Keep per-track data private.
The host build uses the pinned S350 harness, updated for current overview
and optional BPM. An abstention retains its waveform receipt separately.
The original build and a fresh source-bound rebuild produced identical
binary hashes. The 178 paired replays took about 304 s. One job at a
time, 3 GiB virtual limit, 90 s per decode or analyzer. Scoring took 7.48
and 6.84 s, peak 76724 KiB RSS. Capture peak RSS was not recorded.
Both reports matched byte for byte. 282 Python tests passed.

~~~sh
set -eu
umask 077
export PATH="$HOME/.cargo/bin:$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
base="$HOME/.local/share/libapta-audio/rust-rewrite"
source "$base/neural-reference-20261022/venv/bin/activate"
tools="$PWD/tools"
audio=/mnt/d/AI/LIBAPTA/outputs/apta-1.1-acceptance-review/audio
labels="$HOME/apta-dev/dj-final/frozen-labels.csv"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
cd "$(mktemp -d)"
ulimit -v 3145728
timeout 1800 python "$tools/apta_s429_capture.py" "$base" "$audio" > log
timeout 1800 python "$tools/apta_s429_score.py" "$base" "$(tail -1 log)" "$labels" score.json
timeout 1800 python "$tools/apta_s446_capture.py" "$base" "$audio" host > delivery.log
digest=$(sha256sum delivery.json | cut -d' ' -f1)
for name in report check; do
    timeout 1800 python "$tools/apta_s446_score.py" "$base" "$digest" "$labels" "$name.json"
done
cmp report.json check.json
cmp report.json "$tools/../docs/rust/S446-RESULTS.json"
~~~

| Artifact | SHA-256 |
| --- | --- |
| Raw host | ddf6afe862889f1f6a52fcb2612e089245064a66ebe18d8cde8ff2aaa4b37783 |
| Beat-only host | 4dc345cef255aef2db5d21882b08dcd63946f749146e5d734957b7623fd7c429 |
| Private paired replay | eb80a92a03ebcda62c24af8a877ad4c3c49f01fa527d8528e4b7d0843c622dfc |
| Aggregate report | c80a5097c97da1ca7efc95bfc1ad5084bee0c7480d0457a70401a2f9af736d8d |
