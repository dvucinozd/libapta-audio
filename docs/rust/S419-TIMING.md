# S419 local bass and upper attack timing

Parent dcd319851183b6e2bed7ec4b44c1ce86d308842e. Host audit only.
S349 found precise subdivisions on correct slow grids. S388 tested
alternating band strength. Here test whether the relative delay
between bands repeats on the strong and intermediate pulses more
consistently on the four S417 corrections than on correct slow controls.
No new selector or threshold tuning. Keep S341 and all grades.

Use the S418 inputs and time windows, pinned S380 native flux at
512 source frames per hop, identical PCM and S341 stdout. Fit a local
doubled pulse by the phase of the first complex moment at 2B using
the sum of mean-normalized bands. Strong parity is the one with
greater average combined flux at the nearest hop. Ties keep even.
These are local proxies only, with no supplied beat phase.

Use complete adjacent pairs from the fitted phase, one pulse per
parity. Within each band take the strongest local maximum above the
window mean within 20% of the doubled period capped at 80 ms.
Use earliest on ties. Measure signed offsets from each pulse and
upper minus bass delay. A pair supports repetition if both bands
are present at both pulses and their relative delays differ by at
most two hops. Score per window by supported pairs / complete pairs.
Missing peaks count against support. Degenerate windows score zero.
Track score is the mean over all windows. Report coverage, timing
and separation without proposing a threshold.

Freeze before opening model votes and charts. Require all four S417
model fixes strictly above all chart matches at or below 100 BPM
in S417 and both S416 sets. Missing evidence is inconclusive. Report
S415 separately. No pooling of duplicate tracks. Stop this timing
direction on overlap. No training, holdout, hardware or promotion.
Exposed development only. Single worker, 3 GiB VM, 90 s children,
1800 s per stage. Stop on integrity failure, preserve attempts, retry
repairs only. Keep individual traces private.
