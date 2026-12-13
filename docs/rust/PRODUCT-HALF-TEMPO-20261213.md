# S348 half-tempo test across sections

**Reject the accelerator. Keep S341.** The two previous recoveries
repeated, but none of three half-tempo grids improved on 200 additional
GTZAN recordings. No previously passing grid was lost.

## Paired decisions

| Development group | Inputs | Original grids | Passing before | Passing after | Half-tempo grids corrected | Correct grids lost |
|---|---:|---:|---:|---:|---:|---:|
| Additional GTZAN | 200 | 93 | 70 | 70 | 0/3 | 0 |
| S347 | 100 | 49 | 39 | 40 | 1/3 | 0 |
| S342 | 140 | 59 | 42 | 43 | 1/1 | 0 |

All 200 new references supported beat scoring. S342 still includes
one unsupported publication. Half tempo is within 3% relative of
half the reference BPM, restricted to published grids. All 151
passing grids survived, including 21 at or below 100 BPM. No change
to the new set's 118 BPM publications, 95 correct rates, 14 joint
passes or 0.4120 beat macro F1. No meter added on replacements.
The two earlier successes were known before the test.

## What the between-beat attacks tell us

58 new grids had an eligible faster alternative. Six showed consistent
alternating spectral profiles across thirds. Five were already correct,
including one slow control. Accelerating any of them would double the
tempo. The sixth was a genuine half-tempo error. Doubling produced a
rate within 1% and whole F1 of 0.883 but worst-quarter F1 of 0.536,
below 0.70. The other two half-tempo errors had passing faster grids
available (whole F1 0.990 and 0.984, worst quarters 0.958 and 0.913).
Neither showed a stable timbre split. Both failed the bass contrast
check as well. No new proposal passed the original complementary
attack check, so the added test provided no incremental recovery.

These are short-excerpt timbre measurements. They cannot identify
specific drums or establish stability over an entire song. Do not
relax the thresholds on these labels. Stop using alternating timbre
as a required cue. Next, measure whether the timing of intermediate
attacks stays locked to the proposed fast grid across sections,
including local drift and missing attacks. Compare with correct slow
grids on separate material with enough half-tempo errors. A timing
check can reject poor alignment but cannot establish the beat unit
when subdivisions are also precisely timed.

## Design and verification

Baseline 6dce95ca9b32ead0c7fc7b6cc2cd2edf1c1a9258. Same Rust probes,
canonical audio and candidate generation as [S347](PRODUCT-ALTERNATE-BEATS-20261213.md).
Use the S348: prefix for SHA-256 ordering, 20 per genre, also exclude
S347 source MD5s. No identical excerpt PCM hashes within the new set
or against the previous 240. Public GTZAN development only. Recording
overlap unresolved. No holdouts or training. At most 30 seconds per
new recording. The long S341 controls are outside the 31 s experiment
limit. No product edits or board tests.

Test only the nearest double-rate grid within 2%. Retain S347 phase
alignment and complementary fast votes in both halves. Split fast
events chronologically into thirds. Normalize the four capped onset
bands per event to unit sum. For each third, construct separate even
and odd mean spectra from the other two thirds. Require each parity
in every held section to have at least three examples and at least
two thirds strictly closer to its own template by Euclidean distance.
Silence and ties count as misses. Compute this test independently
even if the S347 vote fails. Replace only when both checks pass.

Predeclared requirement of two new half-tempo corrections missed.
No changed unsupported or failed grids, lost correct BPM, passing
grid or joint success. Same [S342 metrics](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md).
Synthetic tests covered stable alternation, changing level, silence,
identical timbres, short input, reversed parity and abstention.
All 200 traced originals matched the plain probe byte for byte.
Both previous baseline score files matched exactly. All predictions
were frozen before scoring.

## Local reproduction

WSL rust-rewrite/s348-20261213 retains the protocol, lock and private
outputs. Use the S347 environment and a fresh copy. Run prep.py with
the data root and test.py. Run run.py with data root, S342 directory
and each of new, prior, old. Check lock and run verify.py. Run bash
score.sh with Python and data root, then summary.py and diagnose.py.
Single BLAS thread, 2 GiB virtual limit, 10 s per probe, 900 s per
cohort. New construction used 365 forced attempts in 27.96 s at
166624 KiB peak RSS. Prior and old replays used 8.43 and 9.67 s
at 166180 and 172404 KiB. Host resources only.

| Artifact | SHA-256 |
|---|---|
| Protocol | e2f68bc2516f672f462efe8675c6bf7f67cde96aa33eb4f5f476807fad9cc75a |
| Selection | 2cc760990f8457b85f25fae3df23e68a78d4ef2fe252ebc8289ab1c2bbd3a45e |
| cross.py | fafa92730098671c1f18d8385714cf2695ad1c61be3324a5af2909435c73cf4c |
| run.py | c83d2a76e372bb71719f23a4e35093229b1616851592a32594e564b6fd8f9656 |
| New outputs | eb0bacab801a9d225427375ebcf548e98db05b03c5c141288c4947bc254ce777 |
| S347 replay | 1fc178c133583028868b77236eb88353d504038a0b08c216bc8e1a14437b2af6 |
| S342 replay | bd4f9e8a9fe4ead2f6e7ffe3081423209004a93275ed18eb4a3eeb7b68f92985 |
| New references | 5608167f60c83f3d931285fc19e70a3bb3de641b84abcbe08d0a8a3c89dba7cb |
