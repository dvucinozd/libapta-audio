# S352 and S353 paired tempo checks, 2026-12-13

**Keep S341. Retain centered correlation only as a host candidate.**
It did not recover any of six missing results. Replacing the default
would lose two correct tempo estimates. Both methods agree on every
full WAV. The previous [740-clip veto](PRODUCT-MISSING-RESULTS-20261213.md)
still stands.

## Paired results

S352 used four complete S302 songs and four ten-minute music WAVs
from S313 and S317. The latter are the first ten minutes of longer
sources. Compare full WAVs and the first 30, 90 and 180 seconds.
S353 added middle and trailing windows at each length after the
initial comparison. Positions may overlap. These are eight previously
exposed recordings, not 80 independent songs. No formal holdout or
new training. Tempo refers to final delivery only.

| Input | Trials | Original BPM within 1% / emitted | Original strict grids / emitted | Centered BPM within 1% / emitted | Centered strict grids / emitted |
|---|---:|---:|---:|---:|---:|
| 30 s, all positions | 24 | 22/22 | 11/15 | 20/22 | 10/16 |
| 90 s, all positions | 24 | 20/20 | 10/12 | 20/20 | 10/12 |
| 180 s, all positions | 24 | 24/24 | 13/15 | 24/24 | 13/15 |
| Full WAV | 8 | 8/8 | 5/5 | 8/8 | 5/5 |
| Total | 80 | 74/74 | 39/47 | 72/74 | 38/48 |

The shadow selector kept every original publication and consulted
the alternative only after complete abstention. All 80 selected
outputs matched the originals byte for byte. Zero regressions, zero
new results. Do not activate this fallback. Standalone centered
outputs matched in 78 cases. Both differences were at 30 s from
the start. One passed grid became half tempo. A correct BPM-only
result became a failed grid near two thirds of the reference speed.

## Where the errors occur

| Position across lengths | BPM emitted / trials | Passing grids / emitted |
|---|---:|---:|
| Start | 19/24 | 11/14 |
| Middle | 23/24 | 11/12 |
| End | 24/24 | 12/16 |

All six missing results were in the first two positions. Increasing
duration did not monotonically improve coverage. In 18 of 24
recording-length groups all three positions had correct BPM. Four of
these groups still contained a failed grid. Six of eight failed grids
were on one recording. Its full WAV correctly delivered tempo only.
Two failures had zero F1 and offsets near half a beat. Other examples
showed progressive drift despite passing the BPM tolerance.

Prioritize phase stability over further switches between these two
rate sources on this material. Test whether beat phase projected
from overlapping windows agrees at common timestamps. Protect good
grids and measure coverage lost to abstention. Treat phase disagreement
as a diagnostic until evaluated on separate full-length recordings.

## Reproduction and limits

Source 7fbf69f0136b041005b07aa19273506797b01fec, S341 host control
and S351 centered probe, firmware sources 05927a0c. Original stereo
48 kHz PCM and sample width preserved. Match reference to WAV SHA-256,
crop Rekordbox beats to the half-open sample window and shift the
origin using exact sample offsets. Require at least 16 beats spanning
80% of the window. All passed support checks. Use frozen S309 metrics,
file reference BPM within 1%, one-to-one F1 within 70 ms at least 0.80
overall and 0.70 in every quarter. No human annotation, meter or board
qualification. Both runs froze outputs before joining reference values.
The first 32 baseline decisions matched S350 and full deliveries matched
archived S341. Require a correct addition with no wrong additions or
changed original publications.

The [optional Rust patch](S351-HOST-CENTERED.patch) reproduces the
second arm in a separate disposable host source copy. Apply with
git apply docs/rust/S351-HOST-CENTERED.patch there only. Keep an
unpatched control. The patch recomputes the clip mean per lag batch
without extra cancellation checks. It is unsuitable for firmware.
In the patched copy rustfmt, cargo test --lib --offline spectral_grid
(8 tests) and cargo clippy --lib --offline -- -D warnings passed.
Rebuilding the WAV adapter against that copy reproduced all 32 S352
centered outputs exactly. The default tree is unchanged.

Local WSL rust-rewrite/s352-20261213 retains protocol.md, lock,
run.py, evaluate.py, sections.md, sections.py, offsets/score353.py,
offsets/combine.py and replay.py. Use a fresh directory, S350 Python
environment, data root, S342 and S350 directories as constructor
arguments. Score with the S342 directory argument after checking
the output hashes. S352 took 15.91 s and S353 14.15 s on host, peak
RSS 211372 and 211040 KiB. Sequential 2 GiB limit, 900 s per run,
60 s per child.

| Artifact | SHA-256 |
|---|---|
| S352 protocol | 1b03e23f5768e6a0a935f12c96a101e34271ae4a94d102354e702d1cf99acae9 |
| S352 outputs | 7a869cc6d1349c61dfee8d40bc3d613292d8d3dc3bf81649a0aeef50f7a72719 |
| S353 protocol | 528460e598545cd5ff380521577bd18ea04a79dd15b08bafa343ac3e40fb0871 |
| S353 outputs | 06e702a6f1cc3789d4c2193b8c066594bd421f50fd7d87d3545b9a6f1b38ae09 |
