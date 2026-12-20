# S463 · Last rate integration screen

Parent 53d2c32b3a85841e37b3c12c1022ac26e58911fc. Use only 34 already
exposed S373 live performances of 60–600 s. Freeze predictions from
[S380](S380-ENVELOPES.md) native paths before opening the S373 .beats
archive. No tuning, transfer, training, phase correction or publication.

Window centres 6000 + 3000*i ms. Compare advances across four hops
on identical paths containing five rates. Baseline is 12 seconds times
mean endpoint BPM / 60. Candidate is four trapezoids of 3 seconds.
Exclude missing rates from both, then unsupported references. Interpolate
fractional beat index linearly between consecutive S373 millisecond
timestamps with no extrapolation. Reject unordered labels. Exclude
intervals intersecting a reference gap over 1500 ms (40 BPM lower limit).
Report unwrapped absolute errors in beats. Partition by whether mean
endpoint rate is within 2% of observed interval BPM, including all
evaluable intervals in the primary outcome.

Require all 34 recordings evaluable, lower median absolute beat error
on a strict majority of recordings (ties within 1e-9 count against),
and no increase in pooled errors >=0.5 beat at identical coverage.
Report paired improvements and regressions at that threshold. Otherwise
close the approach. A pass would justify only a separate development
candidate. Move to MP3 in either case. Synthetic tests and clean committed
source before scoring. One worker, 3 GiB VM, 1800 s per stage, repeat
byte-identically. Only documented technical repairs. Private rows stay
external. No board changes.
