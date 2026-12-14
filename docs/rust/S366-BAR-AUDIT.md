# S366 • P2 independent bar evidence

Preserve S341 and all original scores. Two offline models support
the Rekordbox ordinal in six of nine disagreements. Neither model pair
singles out S341 as correct in a dispute. Independent human listening
is outstanding. Model training overlap with each other and this
development library is unknown.

| S356 group | Both agree with both sources | Only Rekordbox | Only S341 | Neither source | Unresolved |
|---|---:|---:|---:|---:|---:|
| Nine disputes | 0 | 6 | 0 | 1 | 2 |
| Eight controls | 4 | 0 | 0 | 2 | 2 |

Of the six likely APTA mistakes, five need the preceding beat as bar
start and one needs the following beat. The previously frozen S363
broadband accent favors S341 in five of six. Switching to the low
band alone agrees with the models on three of six. A fixed rotation
would break the four corroborated controls. In one dispute both models
choose a third position. Another has opposing qualified votes. In the
last dispute only one model qualifies. On two controls both models
favor another bar position. One of these is the [S365](S365-PAIRS.md)
control with a format-dependent ordinal. Both WAV grids and the raw
frame MP3 support the models with bar F1 1.0, while the original and
remuxed MP3 agree with S341. This cross-check was retrospective.

## Method

Base f7f7cb7. Select all 17 passing S356 grids with a published meter.
Verify input hashes and re-decode complete stereo 48 kHz S16 PCM against
S356. Both estimators receive the same source samples, with their own
resampling and frontend. Neither receives reference timestamps, S341
positions or tempo. Freeze all events before scoring. The development
set and disagreements were already known. No reserved data or training.

Use Beat This! final0 CPU default minimal postprocessing and madmom
eight-member RNNDownBeat ensemble with DBN at 100 fps for 3 and 4.
Round seconds to ms. Compare with the S341 grid using one-to-one
F1 at 70 ms. Require beat F1 at least 0.80, best bar F1 across the
four rotations at least 0.70 and lead at least 0.20. Both time halves
must independently select that position with F1 at least 0.60 and
no tie. Map PQTZ bar starts to the same grid separately. A vote
compares ordinal assignment, not absolute bar timing against DAT.
Require two qualifying models to agree. Retain every abstention.

## Reproduction

Use the S363 private WSL environment, single CPU worker, 3 GiB VM,
90 seconds per decode and 1800 seconds per stage. Two incomplete
single-process attempts hit Viterbi memory exhaustion. No scores
were inspected. Restart from zero with lossless NumPy activations
and separate DBN process. Both previously completed captures matched
byte for byte. Scoring replay was identical. Private artifacts are in
s366-20261214 under the archive root.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=131072
ulimit -Sv 3145728
timeout 1800 python "$tools/apta_s366_capture.py" "$base" features
timeout 1800 python "$tools/apta_s366_capture.py" "$base" events --activations features
LC_ALL=C sha256sum events/*.json > frozen.sha
sha256sum frozen.sha
python "$tools/apta_s366_score.py" "$base" events "$frozen_digest" scores.json
```

Use a new private folder, absolute tools and base paths, and set
frozen_digest to the independently recorded manifest digest.

| Binding | SHA-256 |
|---|---|
| Protocol | 46e139d97440bde7a32e7d9484bf9a8a405a958b0f7af9ca48be721dfe984898 |
| Beat This! final0 | 8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331 |
| madmom weight list | 8034c767bb76b8f853393fa2ec1376eb1af31cc2e5b7d210f13fb3335cd17109 |
| Frozen manifest | f9db6864ccd36c21a66b39de1b6d174b49a3b30962ca7c34ef81e58947d2c0e4 |
| Scores | 5e18b70e7454f6d276bb0d025ea19ffba7fd7753ba747a4d92f1171645660210 |

Next prioritize blind phrase-level listening on disputed and control
examples. Test withholding bar numbering while retaining the beatgrid
when evidence is ambiguous. Require fewer confirmed errors and no
lost confirmed correct bars on separate material before activation.
No firmware, performance or acceptance claim.
