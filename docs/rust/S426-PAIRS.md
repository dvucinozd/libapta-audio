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
