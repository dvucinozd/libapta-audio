# S349 intermediate onset timing, 2026-12-13

**Reject timing as a reason to double tempo. Keep S341.** The offline
rule recovered three of four new half-tempo errors but destroyed 58
correct grids, including all 16 correct slow grids with an alternative.
No product change or hardware trial.

## Paired decisions

| Development group | Inputs | Original grids | Passing before | Fixed | Lost | Passing after |
|---|---:|---:|---:|---:|---:|---:|
| Additional GTZAN | 300 | 140 | 102 | 3 | 58 | 47 |
| S348 | 200 | 93 | 70 | 2 | 37 | 35 |
| S347 | 100 | 49 | 39 | 1 | 24 | 16 |
| S342 | 140 | 59 | 42 | 1 | 24 | 19 |

All new references and 439/440 regression references had complete beat
support. Retain the incomplete original publication in the totals.
The new set had 168 BPM publications and 65 grid changes. Four changes
left a failed grid. Correct BPM fell from 126 to 70, joint passes from
19 to 7, and macro beat F1 from 0.41696 to 0.35263. Among prior clips
the rule lost 85 of 151 passing grids and fixed four failures.
BPM-only outputs and abstentions stayed fixed. Replacements had no meter.

## Intermediate attacks and phase

Of 76 new grids with a faster alternative, 72 aligned to one parity
of the faster grid. The midpoint stream alone passed on 70. There
were 262 unmatched positions among 4384. Five clips had runs of at
least three misses and one failed overall and local coverage. No new
midpoint stream exceeded the phase or drift limits. On the prior set
354 of 6958 positions were unmatched, three streams exceeded the
drift limit, one exceeded absolute phase and three had long gaps.
Counts can overlap. A miss means no qualifying spectral peak in the
window. It does not establish that a musician skipped a beat.

All four new half-tempo grids had a passing faster alternative.
Only three of 225 intermediate positions lacked a peak. Quarter median
offsets ranged from -14.5 to +18 ms. The fourth proposal failed
alignment to the original slow grid despite passing against the
reference. Meanwhile 61/66 correct grids with a faster alternative
passed the midpoint checks. Precise subdivisions are common.

After scoring, shift the expected intermediate positions by half a
fast period and exclude positions beyond the clip. This negative
control reuses the same peak detector on accepted changes only.

| New changes | Original hits | Shifted hits |
|---|---:|---:|
| Three half-tempo fixes | 167/168 | 153/168 |
| 58 previously correct grids | 3091/3247 | 2628/3232 |

High shifted coverage shows that many unrelated positions also have a
nearby attack. The nearest-peak residual can understate actual drift.
A simple speed ceiling also has a cost. 55/58 broken grids and two
of the three fixes proposed more than 180 BPM.

## Decision and next step

Stop automatic octave changes based on alternating timbre or peak
proximity. A post-score audit (pooled.py) of the original 740 clips
found 325 without a final result, 74 with BPM only, 253 passing grids,
87 failed grids and one incomplete reference. Among the 87 failures,
only 26 had a passing alternative in the stored forced candidates.
Using references to count available fixes gives 9/11 half-tempo,
13/31 double-tempo, 4/23 other wrong-rate and 0/22 timing-only cases.
This is a diagnostic upper bound for replacing failed grids with these
candidates. It says nothing about alternative availability on abstentions.

Prioritize tracing the 325 missing results by rejection stage, duration
and reference steadiness before more switches. Distinguish unreliable
short-clip evidence from full-song limitations. Protect the 253 passing
grids. Do not tune a BPM ceiling or phase window on these results.

## Reproduction

Source f3d2472d8bc52ad3a070e6334b9ccaebc122a7e3. Same S341 Rust
probes, 48 kHz preparation and nearest double-rate alternative within
2% as [S348](PRODUCT-HALF-TEMPO-20261213.md). GTZAN development,
30 per genre, S349: ordering prefix and S348 exclusions plus S348
source MD5s. No identical excerpt PCM hashes within the new group
or against the earlier 440. Recording overlap unresolved. No training
or formal holdout. New clips up to 30 s. No full-song timing claim.

Require 24 fast events and 90% of slow beats within 15% of a fast
period of one parity. Use S346 mono flux averaged over mean-normalized
bands. Peaks must exceed local median plus 1.5 median absolute
deviations within 500 ms either side. Match nearest within 70 ms
or 20% of a fast period, whichever is smaller. Independently require
both parities to cover 75% overall and 60% in every quarter with at
least three expected events per quarter. Allow at most two successive
misses. Require absolute quarter median offsets and their range at
most 30 ms, median absolute residual at most 25 ms. Require two new
half-tempo fixes (3% relative around 0.5) and veto any lost passing
BPM, grid or joint result, unsupported change or failed replacement.
Use [S342 scoring](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md).

Private WSL rust-rewrite/s349-20261213 retains protocol.md, lock,
outputs.sha and scripts. Follow S348 environment in a fresh directory.
Run prep.py with data root, test.py, then run.py with data root,
S342 directory and each of new, last, prior, old. Freeze before
scoring. Run verify.py, bash evaluate.sh with Python and data root,
then control.py. Synthetic shift, drift, gap, parity, silence and
peak fixtures passed. All 300 plain baseline outputs matched traced
ones and all three previous baseline score files matched exactly.
One thread, 2 GiB virtual limit, 10 s per probe, 900 s per cohort.
526 forced probes on new audio. Construction took 40.16 s on new
audio and 16.92, 9.10 and 11.35 s on prior groups. Peak RSS across
runs was 171032 KiB.

| Artifact | SHA-256 |
|---|---|
| Protocol | 098bf6e89717df600853d784d277c94a6e49009df17dcd52605f4d8363588d55 |
| Selection | 6bdacd7422ee15ec3ae38b31f354b867423cfa73173228688fe9949de458041f |
| timing.py | 41f7c9b4c15d620cb7d8d6c9c65033c0090a4a18e79f079d0e60d35302a9a891 |
| New | 14966c86c5e282cec6c16b2dd9029d7be9facdd69ea98897592a349e58169210 |
| S348 | 0e82394909b17ac6c331f10c5e4211204e65c42a7a0d5603db277f0c0ac41ede |
| S347 | 5d82e43569785c5626fb8e2f6ee74b64ed96274b8a83f5fbec0c20697ba51b7e |
| S342 | d8985044ddc0a37bb8d60ce2b2daee053bee4ec30c1e7d6c7929a88cb19c6844 |
