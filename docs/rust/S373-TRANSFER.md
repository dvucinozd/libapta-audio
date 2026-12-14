# S373 frozen tracker transfer, 2026-12-14

Host development at b6d7c85. Use the unchanged [S372 tracker](S372-TRACK.md)
after S341. The constructor receives only PCM-derived flux, duration
and S341 output. No labels, external model events or reference tempo
enter the actual detector. Keep raw scores and individual data private.

## Decision

No qualifying gain. Keep S341 and do not port S372. All 73 recordings
had distinct decoded hashes across the checked inventory. One live
recording exceeded ten minutes and was excluded in full. All remaining
live references were variable by the registered rule.

| Collection | In duration | Supported reference | S341 grids emitted | Adapted | Pass before | Pass after |
|---|---:|---:|---:|---:|---:|---:|
| Candombe | 34 | 34 | 4 | 2 | 0 | 0 |
| mshoxxDB | 18 | 10 | 12 | 0 | 5 | 5 |
| BabySlakh | 20 | 9 | 12 | 0 | 6 | 6 |

Emission counts include unknown references. All 38 control deliveries
were unchanged, including 9 stable and 2 variable passes. There were
14 stable, 5 variable and 19 unsupported control clocks. There was no
new live stable control, so stability evidence is limited to replays.

On 30 live performances S341 emitted no final BPM or grid. The tracker's
short-input fallback on these rows means zero beats, not short audio.
Two grids failed the rate gate. Of the two adaptations, both worsened
F1 (0.277 to 0.058 and 0.377 to 0.254). Neither passed before or after.
As an exploratory check, replacing adapted beats with their midpoints
also failed. Interpolating each adapted beat between consecutive labels
and rounding phase to the nearest eighth of a cycle gave a modal delay
of one quarter cycle on both. This does not justify a universal shift.

## Why a better initial tempo is insufficient

The separate annotation-derived test triggered 23 adaptations, with
11 whole-song F1 increases and 12 decreases. Ten seeds lacked local
support and one failed the rate gate. Only one adapted grid passed,
from zero passing seeds. That recording had no actual S341 grid.

In a post hoc capacity check, the peak-to-peak residual of annotated
times around the fitted line exceeded two fitted periods on 24/34
performances (median span 3.72 periods). A ±1-period displacement
cannot exactly reproduce that span while preserving beat indices.
This does not prove that the F1 threshold is unreachable.

The official .beats files supplied the scoring clock. At millisecond
resolution the parallel CSV annotations matched exactly on 33/34.
One CSV omits the first four beats and matches thereafter. Both versions
give the same variability classification. S341 abstained on that file.
Retain the original .beats result.

Next measure local period acquisition directly from PCM on all
eligible songs, including abstentions. Compare local slopes against
annotations separately from phase. Test phase continuity across longer
drift and gaps only after local tempo support is established. Evaluate
full band recordings separately before generalizing the outcome.

## Material and protocol

The new collection is Jure and Rocamora, [Uruguayan candombe drumming,
version 0.1.0](https://zenodo.org/records/6533068), CC BY 4.0, accompanying
“Beat and Downbeat Tracking Based on Rhythmic Patterns Applied to the
Uruguayan Candombe Drumming” (ISMIR 2015). Use all 35 performances
from 1992, 1995 and 2014 with expert beat times. These are percussion
ensembles. Transfer to full band mixes remains open. No known prior
S372 development exposure. Check decoded hashes against S356, the
S369 prior inventory, both S369 collections and this run. Different
transcodes or performances are not ruled out. No training or reserved
acceptance data. Separately replay both [S369](S369-TRANSFER.md)
collections as previously used controls, retaining the MIDI support
policy and requiring identical S341 output and PCM hashes.

Use complete 60–600 s stereo S16 decodes at 48 kHz. Freeze before
scoring. Fit time against sequential annotation index. Classify as
stable when the 90th percentile absolute residual is at most 70 ms.
This is a timing category, not proof of constant or changing tempo.
Keep the original time origin and count absent grids as no pass.
Use S370 beat F1 at 70 ms, at least 0.80 overall and 0.70 per quarter.
Require at least one new variable live pass, no lost pass, no changed
stable pass and no unsupported change. Never pool controls into gains.

A secondary diagnostic fits the same line to expert annotations,
extends the uniform lattice over the recording and supplies it to
S372 in place of S341. The annotation-derived grid is unavailable to
the real detector. It tests reachability and cannot qualify transfer.

## Private replay

Use the S372 WSL environment, S341 replay tree and S369 private archives.
Place the verified Candombe archives in a fresh private directory as
audio.zip and labels.zip. Set one BLAS/OMP thread, 3 GiB VM, 90 seconds
per decode or S341 call and 1800 seconds per stage.

```bash
set -e
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s373_capture.py" "$base" "$outputs" > capture.log
mapfile -t hashes < <(awk '/-frozen.json$/ {print $1}' capture.log)
timeout 1800 python "$tools/apta_s373_score.py" "$base" "${hashes[@]}"
timeout 1800 python "$tools/apta_s373_oracle.py" "${hashes[2]}"
```

All 85 tests passed. Replaying all main scores and recomputing the
secondary scores from saved clocks gave identical results.

| Stage | Seconds | Peak RSS (KiB) |
|---|---:|---:|
| Capture | 159.03 | 304172 |
| Main scoring | 5.50 | 76808 |
| Annotation-derived probe | 88.47 | 289076 |

| Private artifact | SHA-256 |
|---|---|
| protocol.md | 282b41559479fdd44e483ef28215961d8a56a2b87566865d60cdf073ccf5f945 |
| diagnostic.md | dc37b3b444027891cd868ed19c62f716d8c139d7dc0bbf36401d131658705683 |
| music-frozen.json | 664fe93eeea2d23800c2ab7518e887d1ac6399ee148ea15a22c7640313455a7d |
| baby-frozen.json | 7bc37d86780af729e597da30dea40915b36b28ccdd699c1869ec18c9b1adb45c |
| live-frozen.json | 35c5e0bbb405a5813360b1c7768c3eaad92a88120b6c947a94c5d7cddd8b6716 |
| scores.json | f998fe8ef3cb7949ffa477eac8a4cd1d2ea519e33978c52ed2d4469e9ef830c7 |
| oracle.json | ed4dfeea09afa257b0f4b1a6b3898fbe883012a832623a33171e052eaf981fec |
| oracle-scores.json | 8217990ae51b3a3ca13220d20f414646350ba4b974587e0ffa6dc39694e549ca |
