# S389 DJ reference audit — pending Rekordbox analysis

Parent e63b04b. Preserve the [S387](S387-OCTAVES.md) and
[S388](S388-DRUMS.md) decisions. Select exactly the 15 matched S387
proposals on S341 abstentions. Replay all S387 grades before selecting
and verify all 15 PCM hashes after decoding. Private WAVs in
outputs/s389-clock/import use neutral names ordered by PCM hash, 48 kHz
stereo PCM16 without source tags. No firmware, training or grading changes.

## Primary comparison incomplete

Rekordbox 7.3.0 is installed. No matching local analysis pairs were found
at the first inventory. Mode and actual range remain unconfirmed. Import
only the prepared folder. Use Normal with one range covering 85–178 BPM
where possible. Record the displayed range and any restrictions before
interpreting the two disputes. Do not select different ranges by song.
No USB export is needed.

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
preparation. Keep the existing prepared WAVs for the pending comparison.
One worker, 3 GiB VM, 90 seconds per subprocess and 1800 seconds per
host stage. Initial preparation 29.40 s (123352 KiB peak RSS), additional
estimate 28.39 s (116336 KiB). 148 Python tests passed.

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
