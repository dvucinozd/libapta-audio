# S356 and S357 full-song Rekordbox audit, 2026-12-13

**Keep S341.** The baseline returned the right rate on 58 of 61 BPM
publications, but only 43 of 119 songs received a passing grid. Nine
published grids failed timing at a correct BPM. Only eight songs passed
the combined grid, beats-per-bar and downbeat checks.

## S356 results by embedded genre

Each fraction below counts correct results over publications, except
the final column which counts songs with joint success. The BPM column
includes grid publications. Unknown labels are separate. Genre rows
with few songs describe this sample only.

| Genre | Songs | BPM | Beatgrid | Beats per bar | Joint |
|---|---:|---:|---:|---:|---:|
| Rock | 37 | 10/11 | 4/7 | 5/5 | 1 |
| Pop | 37 | 14/16 | 9/12 | 8/8 | 5 |
| Alternative | 11 | 5/5 | 4/5 | 3/3 | 1 |
| Films/Games | 4 | 3/3 | 3/3 | 1/1 | 0 |
| Rap/Hip Hop | 3 | 2/2 | 2/2 | 2/2 | 1 |
| R&B | 2 | 1/1 | 1/1 | 0/0 | 0 |
| Blues | 1 | 1/1 | 0/1 | 0/0 | 0 |
| Metal | 1 | 0/0 | 0/0 | 0/0 | 0 |
| Known tags | 96 | 36/39 | 23/31 | 19/19 | 8 |
| Unknown | 23 | 22/22 | 20/21 | 1/1 | 0 |
| All | 119 | 58/61 | 43/52 | 20/20 | 8 |

The untagged group supplied 20 of the 43 passing grids. All references
had a constant recorded tempo and a repeating four-beat numbering.
Rekordbox does not independently establish a time-signature denominator
here. This sample cannot show whether the analyzer distinguishes 3/4
from 4/4. The downbeat F1 threshold passed on 8/20 meter publications.
Three meter results were on failing grids. On the other 17, rotating
the predicted beat numbers using reference labels could recover all
nine remaining downbeat failures. This is a diagnostic bound only.

## Error analysis

- All 52 grid rates passed. Four timing failures had absolute median
  offsets at least 0.35 beat periods in three or more quarters. Two
  more had quarter medians spanning at least 70 ms. Three remained.
  Uniformly shifting predictions by -26 or +26 ms gave 35 or 44
  passing grids versus 43 unshifted. Do not select offsets per file.
- Of nine tempo-only outputs six passed. The other estimates were
  about 0.75, 1.334 and 1.375 times the reference tempo.
- The 58 missing results failed local spectral energy (44) or had an
  edge peak (14). The initial rate search covered the reference in
  27/58. Both the fundamental and harmonic estimates were correct
  in 24, only the fundamental in one, and neither in 33. The sparse
  quarter search observed in [S350](PRODUCT-MISSING-RESULTS-20261213.md)
  did not cause these full-song abstentions.
- The S351 centered retry on those 58 produced ten results, eight
  correct BPMs, six passing grids out of seven and one joint success.
  The two wrong rates were near half and three quarters of reference.
  Keep the original decisions. No generic retry activation.

## Inputs and checks

Source bab3822d9bcd95e6e518818f08aaaa111b0b8a45, frozen S341 host
control with firmware sources 05927a0c. Local library development
only. Read-only Rekordbox analysis and audio, no database writes,
model training, formal holdout campaign or board run. Previous
exposure and recording overlap unresolved. No identical decoded PCM
among verified sources or against the 60 spent review WAVs and four
S302 controls. Different encodings can mask duplicates.

Unique case-insensitive PPTH basename and unique local file required.
Exclude the earlier MIXANJE folder and sampler presets. Of 127 such
pairs, three were shorter than a minute. Decode all 124 eligible
60 to 600 s sources in full with FFmpeg 6.1.1 at 48 kHz stereo S16
with default gapless handling. Use first comma-separated embedded genre
and classify missing or generic Music as unknown. Compare the EXT
PWV3 duration at 150 Hz within 250 ms and its mean low-five-bit height
against square root of audio RMS in 400 equal-time slices. Require
Pearson r at least 0.30 and a stronger match than every other waveform.
Five pairs failed the nearest-match check. No replacements. Median
verified r was 0.833. This is signal matching, not source authentication.
Verified duration was 8 h 18 min, 92.89 to 592.07 s per song.

Freeze PCM-only predictions before reading DAT PQTZ values. Require
at least 16 ordered beats, 80% span and all four quarters. All 119
passed reference support. Use modal PQTZ BPM within 1% and S309
one-to-one beat F1 within 70 ms at least 0.80 overall and 0.70 per
quarter. Compare cyclic positions only for unbroken 1..3 or 1..4
numbering over at least four bars. Compare phase zero to beat one at
70 ms, F1 at least 0.80. Joint success also requires a passing grid
and correct numerator. The [reference scorer](../../tools/apta_rekordbox_grid.py)
matched the original evaluator on all verified songs, including each
quarter and downbeat F1.

## S357 full-song overlap check

Replay the unchanged [S354 rule](PRODUCT-OVERLAP-PHASE-20261213.md) on
all 52 original grids using verified PCM. Require one failed grid
withdrawn and no lost passes. All 43 correct grids had two comparable
pairs. Of nine failed grids, two had both pairs, four had only one and
three had none. No pair voted to suppress. **Reject activation.**
Overlapping analysis can repeat the same erroneous phase. Missing
window support warrants separate analysis before any new rule.

Next investigate independent evidence for the first beat of the bar
on the 17 passing grids with a meter, holding their beat times fixed.
Require preservation of the eight joint successes. Include music with
independently verified triple meter before claiming meter discrimination.
Separately measure missing-output recovery with tempo-only publication.

## Reproduction and limits

Windows private s356-real-20261213 contains index.py and verify_pool.py.
WSL rust-rewrite/s356-20261213 holds the frozen pool, run.py, lock,
evaluate.py, crosscheck.py, diagnose.py, stages.py, replay.py and
sum357.py. In a fresh copy using the S352 Python environment run
run.py, freeze output, then finalize.sh with the Python path. Run
stages.py and replay.py, freeze replay, then sum357.py. No audio,
identifiers or reference coordinates in Git. Synthetic tests run with
python -m unittest discover -s tools/tests -p test_apta_rekordbox_grid.py.
Sequential, 3 GiB virtual limit, 90 s per child, 1800 s per run.
Full decoding and analysis took 247.20 s at 227992 KiB peak RSS,
overlap replay 103.96 s at 174464 KiB. No embedded timing claim.

| Artifact | SHA-256 |
|---|---|
| S356 protocol | 9bc4bd2210a524c8d26fed0c81716fd8cf578e6411884ef2060b8f22207e99ec |
| Input pool | 6124349874ecef40442a1f58a733ca943951f10f6624d19818a619e11914f912 |
| Constructor | a607fb5dc75e1d74f6c7c30c58af31499ba7b3754978cb07a2f6bf061998a5c3 |
| S356 outputs | 07e79348908aa79244a7184f390f900dda9661434285e5a5ffa7e3ee8ac19a8f |
| Scores | 41fbe651eade5a541c4689925ec1fe08c588f2dd409865c36982dc507aa8c969 |
| S357 protocol | bf15c6cf7ec0dce900ec37c10e7a9f789db3d9a7514b9460fe2b05803659ddab |
| S357 outputs | 9e9b7e95fef09566f8864e52e87f9e41f4c48648b7cae97e6176a115364a387d |

## S358 missing-window diagnostic

Post-score hypothesis from S357, evaluated at ed27dc9 using unchanged
cached S354/S357 outputs. A single missing child grid would withhold
seven of nine failed full grids and none of 43 passing ones. The same
rule would lose 12 of 39 correct paired WAV grids to catch one failure,
and lose 63 of 253 correct short grids to catch 48 failures. One
unsupported short grid would also change. Of those 48 failures, 33
also had wrong BPM. Withholding beats alone would retain those errors.
Reject universal use. The full-song observation needs new evidence.
Local missing.py replays these counts with S350 and S352 directories.

## S359 harmonic changes and bar position

At 8704e74, run a separate frozen exploratory host rule on all 20
original meter publications. Hold tempo, beat positions and meter
fixed. Extract mono audio from the middle 70% between successive
beats, Hann window, 32768-point FFT, sum magnitudes from 65 to
1000 Hz by nearest pitch class, square-root compress and normalize.
Use one minus cosine similarity between consecutive profiles as
novelty. In each half require eight samples per beat position and
a strongest mean above 1.20 times the runner-up. Rotate only on
agreement between halves. Check synthetic chord changes and silence,
then freeze offsets before rejoining the known references.

Three offsets changed. One failed bar alignment became correct,
one correct alignment broke, and one change occurred on a failing
grid. Only seven of eight prior joint passes survived. The aggregate
stayed at eight. Reject this rule. Keep S341. The next priority is
the 24 full-song abstentions where both current rate estimates
matched the reference. Test a BPM-only recovery criterion against
the other 34 cases, then on separate material. Do not equate
agreement between related estimates with correctness.

Local bar.py and rotation_score.py used the S356 environment and
resource limits with a 900 s run cap. Construction took 45.19 s at
246160 KiB peak RSS. Protocol SHA-256
786da4c2e2da6a514faa4ff0bf9fba8dae785ae29c04ef59c494be9b6dc370b9,
frozen offsets SHA-256
3b683661c61971562d61444d20de4bfde54dcdb5800c501cffa9c80ae657ebf0.
