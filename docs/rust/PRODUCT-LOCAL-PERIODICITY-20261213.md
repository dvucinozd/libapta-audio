# S361 local periodicity without section grids

**Reject activation.** The test made no new publication on either
cohort. It preserved all 115 existing full-song results, including
102 grids, and all 740 original short results. Preservation is a
routing invariant. The absence of false additions does not establish
a useful decision rule when there were no additions at all.

| Set | Missing | Both rates correct | Wrong fundamental | Added |
|---|---:|---:|---:|---:|
| S356 full songs | 58 | 24 | 33 | 0 |
| Separate DJ recordings | 5 | 3 | 2 | 0 |

One of the 58 had a correct fundamental and incorrect harmonic estimate.
All 18 target songs had zero passing thirds under the combined power
and dominance rule. No wrong proposal passed all three thirds. In
particular, the wrong S360 addition failed every third, as did both
correct S360 additions. For the nine original BPM-only outputs the
test supported one of six correct deliveries and none of three wrong
ones. All nine were protected from changes. The frozen run measured
256 candidate instances over 72 envelopes. Rates can repeat across
estimators. All available centered estimates were diagnostic only.

## Why the rule failed

Within each third take median normalized power across windows. The
table reports the median of those song values. Rival power is the
strongest competing rate in each window.

| Group | Start | Middle | End |
|---|---:|---:|---:|
| 18 targets, fundamental | 0.00731 | 0.00547 | 0.00431 |
| 18 targets, strongest rival | 0.02750 | 0.02844 | 0.01519 |
| 33 incorrect fundamentals | 0.00048 | 0.00063 | 0.00054 |

Only two targets met the power floor often enough in all three
thirds, four in two, three in one and nine in none. The 33 wrong
fundamentals had counts of zero, one, one and 31 respectively.
Among windows reaching the floor but missing the margin, double
tempo was the most frequent rival for 12 target songs. The other
six had no such windows. Strong subdivision energy can coexist with
the intended pulse. Do not select the strongest frequency as BPM.

## Method and controls

Source 6a849c663c80293d3325fd59076d6b3ac4aa23c1. Reuse the
[S360 cohorts and frozen inputs](PRODUCT-BPM-RECOVERY-20261213.md).
All 58 main and five separate abstentions were measured, along with
nine locked BPM-only controls. Use the original S341 delivery as the
baseline. S360 trial additions were never deployed. Both groups are
previously exposed. No new training, formal holdout or P4 timing claim.

For complete 48 kHz stereo S16 PCM, compute positive change of log
spectral magnitudes on mono, 40 ms Hann, 10 ms hop. Split at 150,
500 and 2000 Hz. Divide each band by its full mean and average.
Divide this envelope in thirds. Within each third use 12 s windows
at 6 s stride plus the final aligned window if needed. No local
beatgrid or local tempo delivery required.

For each fixed rate, subtract each window mean and compute Hann
weighted Fourier power normalized by the product of window weight
sum and weighted signal energy. Require at least 0.01 and at least
1.25 times the strongest competitor at 1/2, 2/3, 3/4, 4/3, 3/2 or
2 times the tested rate. Require at least two windows and 60% support
in each third. Score full fundamental, harmonic retry and available
centered candidates separately. Only the original fundamental can
produce additional centi-BPM, only after quarter edge or energy
rejection at 60 to 600 s with harmonic agreement within 0.5%.
Require a gain on the 18 targets and the separate DJ cohort, no
incorrect, unsupported or changed publications. BPM tolerance 1%.
Freeze decisions before scoring. The 18 targets are a label-side
subgroup and never an input to the rule.

## Reproduction

[Fixed-rate test](../../tools/apta_local_periodicity.py) and
[WAV diagnostic](../../tools/apta_local_periodicity_wav.py) use NumPy.
The diagnostic prints support by third, never edits input or firmware.
Example for 120 BPM with the rate in milli-BPM:

```sh
python tools/apta_local_periodicity_wav.py input.wav 120000
python -m unittest discover -s tools/tests -p test_apta_local_periodicity.py
```

Local WSL rust-rewrite/s361-20261213 contains protocol.md, extract.py,
construct.py, lock, score.py.run and diagnose.py. In a fresh output
copy use S360 paths for data root, S342, S356 and S360 for extraction
and construction. Freeze outputs and pass the same paths plus S350 and
the frozen output digest to score.py.run. Verify source and PCM hashes.
The chunked envelope matched the previous S346 computation on synthetic
fixtures. All 39 targeted Python tests passed. Single worker, 3 GiB
virtual limit, 90 s decode timeout and 1800 s per stage. Extraction
took 287.51 s at 703484 KiB peak RSS and construction 0.91 s at
48744 KiB. No embedded performance inference.

| Artifact | SHA-256 |
|---|---|
| Protocol | a700a4384d4673fd1121da0289ca70d1f9fa156c14a7743b918b259748712dc5 |
| Envelope manifest | 4b32f926a6db90f0f5191f4da87096b670bef6ea6bdddfdc0f71303ebf4c1551 |
| Constructor | 7fee16a63b15ac96633ccc26cbb80b4fe71f313fd33b721abbe5b97e33b378a6 |
| Fixed-rate module | 2d80f3049540312a82ae12a70c92262e65744bc01cc86282315fb8b412b4f47f |
| Frozen outputs | a9a5739b845ec40c5cc32834479902b5a036b72172b664f8de8ee78a413703c8 |

## S362 exploratory ranking audit

After the S361 veto, compare the 18 targets with the 33 wrong
fundamentals. For each song use the lowest of the three median
window powers, computed either at the original rate alone or by
adding its double within each window before taking medians.

| Measure | Fundamental | Fundamental plus double |
|---|---:|---:|
| Target median | 0.003332 | 0.022636 |
| Wrong-rate median | 0.000375 | 0.001284 |
| Target ranked higher / 594 pairs | 536 | 555 |
| Targets above every wrong control | 6 | 1 |

No ties. Pair counts reuse songs and are not independent trials or
publication accuracy. Including the double improved overall ranking
but raised the strongest false response relative to the targets.
The categories overlap. Six observations above a retrospective
maximum are not six validated recoveries. The original S361 rule also
rejected all ten rounded S351 retry deliveries, including both wrong
and all eight correct rates. This check is separate from the 256
trace instances.

Keep all changes offline. Do not select a threshold on these examples.
Measure whether the ranking holds on more full songs with known wrong
fundamentals. The five separate DJ abstentions contain only two such
controls. Avoid another decision rule until that comparison is possible.
Local order.py takes the S356 and S360 directories. Its SHA-256 is
66ca2203d5e678a54f7fe8db5c9cfe9417e31034ff5e07ea66a47e4c5ca53459.
