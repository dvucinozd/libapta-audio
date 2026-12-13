# S350 and S351 missing final results, 2026-12-13

**Keep S341.** Short duration explains the final rejection in all 325
cases. It cannot explain away the early tempo errors. Denser spectral
sampling alone recovered nothing. Centered correlation found 36 new
passing grids but also 31 failed grids. Reject both publication rules.

## Trace of the 325 missing results

Replay the [S349 inputs](PRODUCT-INTERMEDIATE-TIMING-20261213.md) at
942eb9a910ad2cfce4b1a847989829483acc2d70 with the S341 host delivery
path from ruzina-apta 05927a0c. All 740 original outputs matched.
Both experiments reran only original abstentions. All 415 publications
including 253 strict grid passes are byte-identical by construction.
This does not validate replacing the primary analyzer globally.

304 GTZAN and 21 Ballroom abstentions span 29.95 to 31.79 s. 199
have steady annotations (at least 80% of intervals within 3% of the
median) and 126 do not. All reached the same sequence in
rust/src/spectral_grid.rs.

1. Neither phase peak in select_phase had sufficient nearby support
   in all four quarters, both at the fundamental and on harmonic retry.
   This differs from a tie between two supported peaks, which permits BPM.
2. In start_quarter the first quarter's +/-1% band contained fewer
   than three integer samples. Without an interior peak the local
   tempo fallback cannot run. At 120 BPM a 30 s clip has about 15
   beats per quarter. Four samples per cycle give a center near bin
   60 and only bin 60 in the band. Even a perfectly centered band
   needs about 50 s at this tempo for three samples.
3. Earlier, the initial +/-2.5% search band around 5625/lag covered
   the reference rate in just 50/325 cases. Refined fundamental BPM
   was within 1% in 30 cases. The harmonic retry covered those 30
   plus eight. Neither estimate was correct in 287. Dropping the
   last rejection would publish many wrong rates.

## Paired duration controls

Use the same eight real S341 music WAVs and two generated controls
at 30, 90, 180 seconds and full length, always from sample zero.
All ten full outputs matched the archived S341 file byte for byte.

| Real music prefix | Final BPM including grids | Grid | No result |
|---|---:|---:|---:|
| 30 s | 6 | 4 | 2 |
| 90 s | 5 | 5 | 3 |
| 180 s | 8 | 5 | 0 |
| Full | 8 | 5 | 0 |

Both generated controls delivered grids at every duration. The two
30 s failures hit the short-band check. At 90 s all three failures
hit the edge-peak check. Longer excerpts change both content and
frequency resolution. This is a delivery check, not a correctness
test. Full versions of the 325 clips were not measured.

## Isolated host experiments

**S350.** Change quarter frequency sampling only from 4x to 32x.
Retain the window, interior peak, energy, phase and agreement checks.
All 325 got past the first short-band check. 289 failed the interior
peak check and 36 failed the energy check. No new output. More
spectral samples cannot provide more observed beats.

**S351.** Start again from S341. Subtract the clip mean from both
sides of lag correlation, guarding zero energy. The original code
subtracts it only after lag selection. A common positive component
can flatten the differences between lag scores and give the 125 BPM
prior more influence. Keep the prior and every downstream gate.
Selected lags 41 through 48 fell from 250 to 88. The initial band
covered 138 references instead of 50 (91 gained and three lost,
counted before the correlation floor). 36 retries failed that floor,
212 still failed the short-band test and 77 published.

| New delivery | Count | Correct BPM | Passing grid |
|---|---:|---:|---:|
| Grid | 67 | 44 | 36 |
| BPM only | 10 | 7 | n/a |

Of 26 wrong rates, 11 were half and 14 double within 3% relative.
Eight grids failed timing at correct rate. 29 new meter publications
included 28 correct fractions but only seven joint successes. The
shadow would raise strict grid passes from 253 to 289 while raising
failed supported grids from 87 to 118. Both predeclared tests require
a gain with zero wrong additions. No tuning on these labels.

## Next decision

Keep centered correlation as a candidate generator only. Before
another selection experiment, measure competing octave evidence
on separate development audio with full-length references and paired
short prefixes. Score correct BPM, phase and bar position separately.
Include correct slow and fast grids as controls. Avoid widening the
quarter band or accepting an unverified tempo on rejection.

## Reproduction

Private WSL rust-rewrite/s350-20261213 and its centered subdirectory
retain protocols, probe.py, lock, Rust host copies, frozen outputs
and evaluate.sh. Use fresh copies with the S349 data and Python
environment. Build with cargo build --offline --locked --release.
Check the two synthetic 120 BPM fixtures and run probe.py with the
data root, S342 and S349 directories and short (also long for S350).
Freeze before scoring. Run evaluate.sh with Python and data root,
then audit.py or centered/counts.py. All four baseline score files
matched S349. Use [S342 metrics](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md).
These are exposed development recordings, with no transfer, release
or board claim. No new training or holdout access.

Sequential probes, 2 GiB virtual limit per process, 900 s per cohort,
10 s per short probe and 60 s per long probe. S350 short took 32.17 s
at 30692 KiB peak RSS, paired controls 44.23 s at 92992 KiB and S351
short 27.33 s at 30656 KiB. No embedded timing inference.

| SHA-256 | S350 | S351 |
|---|---|---|
| Protocol | 0c8212d1b7ac02650ec46cd6b808a08e48656060d6a0f828614824c0c035e1fd | 0e479d70679d96bbdba4bf226a1f944e21322392a6fb53a1a34e94d7d8739cb3 |
| Probe binary | 63a428fcb5a70b560ad6efdfb417a97503757cae8a40228481c72de3cce164cb | a94cfa0723b04d8a43ae8a366286c0ad11b349f43311e2ee79030af04de538a4 |
| outputs.sha | 32b2c52639ca6832203f69d09ccad440edf024a01c457a8b2f4ee26ea3e33b62 | 0caf8e9700b7dc8c69f806d8e955c7237088042732cc57878b20551b59c7275a |
