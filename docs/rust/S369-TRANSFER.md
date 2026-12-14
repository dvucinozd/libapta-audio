# S369 independent bar suppression check, 2026-12-14

Keep S341 unchanged. Do not port [S368](S368-BASS-VETO.md). On two
new development collections the rule suppressed no supported disagreement.
There were too few comparisons to estimate general reliability.

## Frozen screen

At e55e8e53, require at least one natural disagreement suppressed on a
passing beat grid and zero lost correct controls. No BPM or beat change
allowed. With no supported withdrawals the screen is inconclusive and
cannot justify promotion. No threshold tuning, listening, training,
reserved evaluation, firmware or device test.

Use every complete mixture lasting 60–600 s. All 38 qualified (142 min).
FFmpeg decoded 48 kHz stereo PCM16 hashes were distinct across both sets
and did not match the checked S356, DJ and short-clip PCM hashes. This
cannot exclude different versions of the same music. Freeze S341 output
and unchanged S368 decisions per collection before reading its MIDI.

Use explicit constant 4/4 from tick zero and an unambiguous tempo map.
Cross-correlate binary MIDI attacks with positive log RMS increments
(10 ms bins, ±1 s search). Require peak ≥0.10 within ±70 ms of zero.
Never translate labels. Require beat F1 at 70 ms ≥0.80 overall and
≥0.70 in each time quarter. Compare published 4/4 first beats against
every fourth MIDI quarter note from zero, requiring F1 ≥0.80.
These are arrangement clocks, with possible pickup and rendering errors.
They do not establish perceptual truth or performance on live recordings.

| Collection | All | Clock supported | Beat pass | With 4/4 on passing grid | Agree | Disagree | Suppressed disagreements | Lost agreements |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mshoxxDB | 18 | 10 | 5 | 4 | 2 | 2 | 0 | 0 |
| BabySlakh | 20 | 9 | 6 | 3 | 2 | 1 | 0 | 0 |
| Total | 38 | 19 | 11 | 7 | 4 | 3 | 0 | 0 |

Ten uncertain synchronizations, five other or changing meters, three
missing signatures and one conflicting tempo map were excluded.
S341 published fourteen 4/4 and one 3/4 overall. BPM and beat times
were preserved. Separately, rotating the four matching assignments by
each wrong offset triggered suppression in 2/6 and 3/6 trials respectively.
These artificial errors do not count as natural detections.

The sole suppression across all 38 failed mixture synchronization (−660 ms).
A post hoc check paired each of its five MIDI tracks with the corresponding
equal-length FLAC stem, using the same onset measure on mono PCM.
Four passed, including two peaks above 0.64 at zero lag. At zero shift
S341 beat F1 was 0.952 (worst quarter 0.812), first-beat F1 was 0.920,
and every alternative rotation scored below 0.030. This suggests a false
suppression. Keep the original exclusion. Next investigate beat phase
and drift on the existing paired recordings before revisiting bar numbering.

## Private replay

Use Python 3.11+, NumPy, mido, FFmpeg and the private S341 replay tree.
Keep archives, labels and captures outside Git. In a fresh private directory
place the verified archives as music.zip and baby.zip. For each name run
the following with the repository tools directory, private replay root
and prior output directory supplied as environment variables.

```sh
python "$tools/apta_s369_transfer.py" "$base" "$outputs" "$name" > "$name.log" &&
python "$tools/apta_s369_score.py" "$name" "$(tail -1 "$name.log")"
```

The archive inventory corrected the expected BabySlakh count from 10
to 20 before its capture. Scoring rejects conflicting simultaneous tempos.
Both score files reproduced from the frozen captures.

| SHA-256 | Digest |
|---|---|
| Protocol | 3c480c732148696b12d5728a43beed533c4e1aec67e87cb9314bda7d7bdf24f0 |
| music capture | da4bef1cb9b3cdf549e55dc22ae756514781ccc32b440750179b93ae30239d2c |
| baby capture | 864e974044cfd8d815e22ecc779e24f2e41944994bdade4b243a5a76e7d7efd7 |

Sources include Michael Taenzer, [mshoxxDB v1.1](https://zenodo.org/records/15881577)
(ISMIR 2024 LBD, CC BY-NC-SA 4.0), and Manilow, Wichern, Seetharaman
and Le Roux, [BabySlakh 16 kHz](https://zenodo.org/records/4603844)
(Slakh, WASPAA 2019, CC BY 4.0). No dataset redistribution.
