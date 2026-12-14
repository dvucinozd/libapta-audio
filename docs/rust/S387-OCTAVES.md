# S387 matched slow and fast electronic tracks

Parent 634f0f7. **Reject for publication.** The diagnostic recovered
13 correct missing BPMs in matched pairs but also added one half-rate
and one double-rate error. Both errors had four agreeing quarters.
Keep S341 unchanged. S381 added nothing on this sample.

## Selection and isolation

Use the [official track catalogue](https://osu.ppy.sh/beatmaps/artists/tracks)
and [S386 timing conventions](S386-DANCE.md). Select by catalogue rate
before analyzing PCM. Include the first search page for 85–89 BPM and
one page each for 170, 172, 174, 176, 178 BPM. Filter for electronic
genres and duration at least one minute. Exclude the nine earlier artist
entries, the label entry and prior artist names in URLs. In SHA-256 URL
order pair each slow entry with the first unused fast artist at twice
the listed rate, excluding all slow artist IDs. Retain the private
selection script and snapshot. No replacements.

32 distinct titles across 30 primary artist names, 115.6–349.1 s. No
exact PCM duplicates within the set or against the S386 inventory and
its predecessors. Artist IDs and hashes cannot exclude every collaboration
or alternate encoding. This tests map-level conventions in a narrow tempo
range. It does not establish a general tempo detector or a perceived pulse.

Only PCM enters the diagnostic, without pair, genre, IDs or rate labels.
The catalogue was used to balance selection. Chart parsing and grading
followed frozen capture. Require S386 stable maps within 1% of the listed
rates and the fast rate within 1% of twice the slow one. Two variable
maps excluded their two pairs. Of the four excluded songs one stable
song received a correct proposal and three received none.

## Frozen rule

Use S375 log amplitude bands at 100 Hz. Split positive differences into
four quarters. Standardize each band, clip at three standard deviations
and center. Find the slow rate from 80 to 95 BPM in 0.1 steps maximizing
mean normalized autocorrelation at 1, 2, 4 and 8 slow periods. Denote the
first three correlations by A, B and C. Contrast (B − A) − (C − B)
measures whether the two-period recurrence stands out relative to
the four-period recurrence. A quarter votes fast at +0.02 or above,
slow at −0.02 or below, only within 1% of the median slow rate.
Require three agreeing quarters and return the median at the chosen
level. Apply only to S341 abstentions for publication simulation.

Require eight valid pairs, at least two correct additions per class,
zero wrong or unsupported additions including exclusions and unchanged
existing outputs. Grade within 1% of the chart BPM.

## Results

| Matched group | S341 correct / other / absent | Added correct | Added half | Added double | Still missing |
|---|---|---:|---:|---:|---:|
| Slow | 5 / 1 / 8 | 6 | 0 | 1 | 1 |
| Fast | 0 / 1 / 13 | 7 | 1 | 0 | 5 |

Without bypass, 15 of 28 diagnostic estimates were correct, five selected
the opposite level and eight abstained. Bypass preserved all seven
published outputs including two existing errors. The four matched pairs
listed at 87/174 had no S341 publications. The diagnostic recovered all
four slow rates and two fast rates, leaving two fast cases unanswered.
This subgroup is descriptive. Increasing required agreement to four
quarters alone would retain both new errors across the broader set.

Next test whether an independent cue from the relative timing of low
drum attacks and higher-frequency backbeats can veto a wrong level.
Use these pairs only for development, include both errors and all 13
correct recoveries, then require a fresh artist-disjoint transfer before
any port. Do not select thresholds from the nominal 87/174 subset.

## Reproduction

Use the private numbered packages, bindings and nominal manifest in the
S386 environment. One worker, 3 GiB VM, 90 s child and 1800 s stage limits.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s387_capture.py" "$base" . capture.json > log
timeout 1800 python "$tools/apta_s387_score.py" . capture.json "$(tail -1 log)" scores.json
```

141 tests passed. Repeated capture and scoring were byte-identical.
The post-score vote audit leaves grades unchanged. S386 grading replay
also matched after sharing the audio reader. Capture took 73.20 s
(285340 KiB peak RSS), scoring 1.43 s (52428 KiB). No firmware, hardware,
model training, formal holdout or release changes.

| Private artifact | SHA-256 |
|---|---|
| Protocol | 035be6e07bc302861acc10ee494e0c521118fe2d7a083f9ba33646231353a395 |
| Packages manifest | b5f6f8607cf0033dd06b9aac0f1ca579750889f4a16f54fcbb574f07a74d3e24 |
| Capture | 49bc5ee81c9eb1de1590a7ddeeb6283fcd56e94cdc114b78d99e1810aa75a8f0 |
| Scores | afc7bd15df6e4832dfa5ed13aedac63e76a0b61b37aaba981a79e01a40dae4b3 |
