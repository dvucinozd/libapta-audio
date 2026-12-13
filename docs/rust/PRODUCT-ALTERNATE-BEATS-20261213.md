# S347 alternate beats on separate development audio

**Reject the bidirectional selector. Keep S341.** One corrected half-tempo
grid hid the loss of a previously perfect grid in the aggregate count.
Do not promote a faster-only variant on these results.

## Paired host results

| Group | Inputs | Original grids | Octave comparison available | Passing before | Preserved | Added | Lost | Passing after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Additional GTZAN development | 100 | 49 | 34 | 39 | 38 | 1 | 1 | 39 |
| S342 regression | 140 | 59 | 36 | 42 | 42 | 1 | 0 | 43 |

All new references and 139 original references had full beat support.
The original incomplete reference remains in the denominator. The new
set had 56 BPM publications, 44 within 1% both times, five joint passes
both times and no passing grid on five triple-meter recordings. Two
references provide beat times only. Their meter and downbeats remain
unknown. Beat macro F1 with trim5 fell from 0.44985 to 0.44974 on new
audio and rose from 0.37431 to 0.37665 on the regression set.

On the new set, three published grids were at half tempo and three
at double tempo (within 3% relative). Forced Rust candidates contained
a passing alternative in two and three cases respectively. The selector
corrected one half-tempo grid (whole F1 0.667 to 0.996) and no double
tempo. It slowed a correct 4/4 grid (F1 1.000 to 0.667), also losing
its meter. On S342 the only change fixed the one published half-tempo
grid. All five double-tempo grids stayed unchanged. BPM-only results
and abstentions were never changed.

## Why the slowdown failed

Of 12 new recordings with a slower alternative, eight had correct
original grids. The one accepted slowdown was among those eight.
Bass contrast between alternating beats was 1.72 and 2.04 across the
two halves, with midrange contrast 2.17 and 1.91. Both halves strongly
favored slowing down even though every original beat matched.
All three genuine double-tempo errors failed the bass contrast test.
The strongest ratio in any of their halves was 1.33. One switched
bass parity. Strong alternating accents can be part of the correct
beat sequence. Increasing the contrast requirement cannot recover
these three errors.

Stop using alternate-beat contrast alone to authorize a slowdown.
The two successful accelerations are exploratory. Before another
implementation, register a separate development test of whether
intervening attacks form a stable, complementary percussion pattern
across sections, including correct slow grids as negative controls.
Require new octave recoveries with no paired losses. Keep the two
directions separate and do not adjust S347 thresholds on these labels.

## Frozen design and checks

Source 8e8de6e11291f58e0b668d24351db3a19b8fa422. Same host Rust
probes and lag family as [S346](PRODUCT-MULTI-TEMPO-20261213.md).
[S342 scoring](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md) unchanged.
GTZAN archive, index and annotation checkout verified against the
neural reference protocol. Exclude both earlier prepared selections
by audio MD5, known corrupt audio, missing annotation files and exact
duplicates. Sort by SHA-256 of S347: prefixed to source ID within each
genre and take ten each. Use canonical 48 kHz stereo PCM16 up to 30 s.
No matching excerpt PCM hashes within the new set or against S342.
Recording and performance overlap unresolved. Public development only,
no training, formal holdout or physical qualification.

For each existing grid, test the nearest available half and double
rate grids within 2%, breaking ties by lower lag. Require 24 fast beats
and at least 90% of slow beats aligned to the same fast parity within
15% of a fast period. Use S346 four-band onset maxima at fast beats,
normalize each band by its mean and cap at four. Compare even and odd
means in each half. Require the same stronger bass parity with ratio
at least 1.4 in both halves. Favor fast if opposite midrange is at least
1.25 times stronger and weaker total at least 60% of stronger total.
Favor slow if bass parity matches slow beats and also leads midrange
by 1.4 and total by 1.25. Require the same decision in both halves
and only one decisive proposal. Withhold meter on replacement. Reject
any lost correct BPM, grid or joint pass, failed or unsupported change,
or lack of octave recovery on new data.

Synthetic fast, slow, equal bass, phase, length and missing-half checks
passed. Fixed an argument unpacking error before construction. Froze both
outputs before reading reference values. The scorer accepted single-column
beat annotations as unknown position without changing predictions.
All 100 baseline outputs matched a separate uninstrumented replay.
Original baseline scores matched S342 byte for byte. The ten S341 long
controls exceed the 31 s scope and were not rerun.

## Local reproduction

Private WSL rust-rewrite/s347-20261213 retains protocol.md, lock,
prep.py, alternate.py, pulse.py, run.py, test.py, scoring and audit.
Use a fresh directory, neural-reference Python, libapta tools and S309
helpers on PYTHONPATH. Run prep.py with the data root, then test.py.
Run run.py with data root, S342 directory and new then old. Verify
hashes, then bash score.sh with Python and data root, followed by
summary.py, verify.py and audit.py. One BLAS thread, 2 GiB virtual
limit, 900 s per cohort, 10 s per probe. New construction used 181
forced attempts, 15.65 s and 170444 KiB peak RSS. Frozen regression
replay used 10.35 s and 169260 KiB. No target timing inference.

| Artifact | SHA-256 |
|---|---|
| Protocol | 154476c6d4c73d608168c95f1db2547aba4bbe8de8119688cba748a4da00be17 |
| Selection | 92632f8f0085d3e05a74c4dc99111fd8b854c5c5c5ad3ec781469a4f16f49227 |
| Selector | f834fe3de5512e273a0e07d382b182dad0bddefa40efcf49e2e5a7fa4c7f9b0c |
| Constructor | d269760e7c32a2d7dee8096568421ec785fee82bbfca51926ac5522ec43212d4 |
| New outputs | 6a9189f7635330d6a6e302e9cbcb354a8ebe176098336451e46b1e8d544e396d |
| Regression outputs | b411bb05a88b0da96ab994e52dd40c4acac0658b4bb92604ad908b1befe5565d |
| New references | 272e05ace136878c2a4680a66a98830ffade2c801990b0af39f06d51ebee57cb |
