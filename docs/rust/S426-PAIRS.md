# S426 matched rival audit

Parent 92e7f48d9c34ad7bba9a8b72d21af28d9e25e34d. Diagnostic on all
299 exposed S425 inputs only. No new selector, training, holdout,
original grade changes or firmware. Recording independence unknown.
Test whether stronger evidence for a rival distinguishes wrong S425
votes from matching votes facing comparable rivals.

Before grading, replay the pinned S425 choices. For every voted
track freeze all directed rival/choice ratios and rival minus choice
support fractions across all S398 windows (including silence) for
smoothed path, strongest peak and any top-three peak within 1%.
Also compare local rank and agreement with the first native scan.
For S356 check agreement with any S421 native top-three scan and
record native rates for a separate reference-assisted ceiling.
Use the local rate as denominator for agreement.

Replay S425 score and clocks unchanged. For each wrong vote with
an available correct rival, compare with every correct vote with a
rival ratio within 2% relative to the error ratio, same DAT/chart
family and selected speed (slow <=100 BPM, fast above). Use nearest
ratio per control song, earlier rank on ties. Allow reuse across
errors. Report unmatched errors and unique controls. Compare all
evidence gaps to each error's matched control range and median,
count strictly positive gaps for each side. An overlapping or
reversed comparison prevents claiming a uniformly stronger signal.
Separate unmatched or singleton comparisons. Cross-tab native access
on all S356 votes. No threshold fitting or automatic switches.
One worker, 3 GiB VM, 1800 s per stage. Preserve failed attempts,
stop on integrity failure, retry repairs only. Private records outside Git.

## Result — no uniform separation

The pinned S425 decisions and complete grade report replayed. Of 94
votes, 52 matched, 32 disagreed with a matching alternative, two
disagreed without one and eight lacked a supported reference. No new
deliveries. Speeds below refer to the selected rate, not the label.

| Family | Errors with rival | Matched | Unique controls used / available | Links | Missing rival | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| DAT slow | 1 | 1 | 9/10 | 9 | 0 | 0 |
| DAT fast | 1 | 1 | 7/11 | 7 | 1 | 0 |
| Chart slow | 21 | 21 | 9/9 | 189 | 1 | 4 |
| Chart fast | 9 | 1 | 22/22 | 22 | 0 | 4 |

No singletons. The eight unmatched fast chart errors remain unresolved.
Each slow chart error used the same nine songs, so 189 links represent
only nine distinct controls. Do not treat links as independent trials.

For slow charts, these are rival minus selected gaps. The first five
numeric columns count errors and the last counts reused control links.

| Evidence | Above range | Inside | Below | Above median | Positive | Control positive |
|---|---:|---:|---:|---:|---:|---:|
| Smoothed path | 5 | 16 | 0 | 6 | 2 | 0 |
| Strongest peak | 4 | 17 | 0 | 14 | 0 | 0 |
| Any top-three peak | 9 | 10 | 2 | 13 | 9 | 21 |
| Better local rank | 2 | 19 | 0 | 2 | 2 | 0 |
| First native scan | 0 | 21 | 0 | 0 | 0 | 0 |

The three other matched errors fell inside every marginal range
except the fast DAT strongest-peak gap, which exceeded its controls
but remained nonpositive. No positive gap on those errors. Among
their controls any-peak was positive on 3/9 slow DAT, 1/7 fast DAT
and 0/22 fast chart links. Any native scan favored the rival on one
slow DAT control. All other control positive counts were zero.

Exploratory cross-tab: 10/24 matched errors were inside all marginal
ranges (eight slow charts, one fast chart and one slow DAT). This
does not exclude joint information. One unique slow chart control
accounts for all 21 positive any-peak links. Switching on that sign
would lose a correct choice. Do not tune a cutoff on these samples.

### Native access on S356

| Local vote | Native first hit | Second only as first hit | Third as first hit | No hit |
|---|---:|---:|---:|---:|
| 21 correct | 8 | 11 | 0 | 2 |
| 2 wrong with correct rival | 0 | 1 | 0 | 1 |
| 1 wrong without correct rival | 0 | 0 | 0 | 1 |

Of the 13 corrected first misses, 11 already had a reference match
in the second native scan. These are S421 offline shadow scans.
They do not establish which rate to select or extra P4 cost. In
particular, native agreement did not uniquely favor the correct
rival on either matched DAT error.

Keep S341. Next test how often the second native scan corroborates
the local winner exclusively across all 47 remaining S356 cases,
including correct first estimates and abstentions. Check availability
of equivalent evidence outside S356 before claiming transfer.
Do not automatically promote second rank or introduce a new search.

## Reproduction

Frozen code 61a2e796b01675f3ec833cc97343daefca09a611. S425 WSL
environment and private archives, empty working directory. All 255
Python tests passed. Capture 1.82 s at 58312 KiB peak RSS, first
grade 10.92 s at 113588 KiB. Two grades were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s426_pairs.py" "$base" > hash
for out in score check; do
    timeout 1800 python "$tools/apta_s426_score.py" "$base" "$(cat hash)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Pairs | 84d64b243c0665d3b9933c4a6c7ba89fbd287481430790bb6ff39f389429e67f |
| Score | 9a032073ffce2027cfc16d8ebcfe3581b2744c30bc05df222f098964d5cae7a2 |
