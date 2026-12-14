# S389 DJ reference audit — both disputed chart rates supported

Parent e63b04b. Preserve the [S387](S387-OCTAVES.md) and
[S388](S388-DRUMS.md) decisions. Select exactly the 15 matched S387
proposals on S341 abstentions. Replay all S387 grades before selecting
and verify all 15 PCM hashes after decoding. Private WAVs in
outputs/s389-clock/import use neutral names ordered by PCM hash, 48 kHz
stereo PCM16 without source tags. No firmware, training or grading changes.

## Primary comparison at d207aa62

Rekordbox 7.3.0 imported the prepared folder in one batch on 2026-12-14.
Collection grew from 473 to 488. Automatic analysis started without a
settings prompt. Saved trackAnalysisMode was 0 and trackAnalysisBpmRange
was 1. The displayed mode and range could not be verified. Treat this
as an automatic run with observed outputs spanning 85–178 BPM. No
per-song adjustments or USB export.

At 1% tolerance, Rekordbox agreed with the chart on both disputed
rates, one half-rate and one double-rate proposal from S387. On 12 of
13 controls it agreed with both the chart and S387. On the remaining
control it doubled their common rate. Overall chart agreement was
14/15 for Rekordbox and 13/15 for S387 on this selected sample.
Retain both original S387 errors. Keep S341 frozen. These tracks
were selected on proposal availability and cannot estimate general
accuracy or establish a preferred human pulse.

All 15 DAT/EXT pairs passed the checks below. All 60 quarter peaks
had zero lag with minimum correlation 0.673. A fresh replay reproduced
every score, pair hash and alignment.

Collect only the matching DAT and EXT pairs. Require matching PPTH names,
PQTZ and PQT2 agreement, a constant grid and the original PCM. Verify
PWV3 length within 38 frames and correlation at least 0.30 with the
peak within one 150 Hz frame in every quarter. On the four earlier
S365 direct 48 kHz controls all 16 peaks were at zero lag. Compare
modal rate within 1% separately against the chart and the proposal.
Agreement between algorithms is not a new ground truth.

## Supplementary estimate

Ubuntu SoundStretch 2.3.2 standalone -bpm on the same verified WAVs,
without Mixxx postprocessing. Packaged BPMDetect header limits 45–190
BPM. Of 13 matching controls, four estimates matched both, eight matched
neither and one had no detection. Both contested tracks returned a third
rate outside both tolerances. This cannot adjudicate either disagreement.
Do not replace the primary comparison or activate S387.

## Reproduction

Use the S387 environment and empty private working directory for initial
preparation. Keep the existing prepared WAVs and reference pairs for replay.
One worker, 3 GiB VM, 90 seconds per subprocess and 1800 seconds per
host stage. Initial preparation 29.40 s (123352 KiB peak RSS), additional
estimate 28.39 s (116336 KiB), collection 21.06 s (52044 KiB),
scoring 6.50 s (329492 KiB). 148 Python tests passed.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s389_reference.py" "$s387" --prepare
timeout 1800 python "$tools/apta_s389_soundstretch.py" "$s387" "$soundstretch"
# After the 15 local Rekordbox analyses finish
timeout 1800 python "$tools/apta_s389_reference.py" "$s387" --collect "$usbanlz"
timeout 1800 python "$tools/apta_s389_reference.py" "$s387"
```

| Private artifact | SHA-256 |
|---|---|
| Protocol | 76bfc32e9ce3b4ee88703ac0dd32f89df44f928cc331ec25c9af7737b717c861 |
| Supplementary protocol | 45b8d5d010f572c91c4e0f67dd12614d13ce257f16e9325195a039dc672e9fdc |
| Supplementary estimates | 4ce6370df8fbef109b014810b3f507369728a724cb7d4e197e01bb5bf6d7e5de |
| Rekordbox scores | 60c94783f1c9d097e47e4f677230a3fc28b819411fe143b3e77462247569dd20 |
