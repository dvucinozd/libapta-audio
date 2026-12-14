# S394 fractional-lag isolation

Parent a751fa0. Diagnostic host-only test on exposed development data.
Hypothesis: linear interpolation biases the contrast when different
multiples of the same pulse have different fractional frame positions.
Replace only interpolation of the normalized 100 Hz autocorrelation
by normalized Lanczos sinc with radius 16 (32 taps). Use integer lags
up through 616 to cover the 600-frame endpoint. Keep S387 and S390
search, normalization, thresholds, bypass and grading unchanged.

First repeat the S393 equal Gaussian pulses (160 trials, five targets,
two widths, 16 subframe offsets, 40 s). Require reduced false votes
at absolute contrast >=0.02 and no slow-to-fast reversal at 181/186.
Check integer identity, DC, known fractional sinusoid and alternating
accents. Report residual votes. Then replay all 20 S392 variants and
the 32+26 S390 tracks for diagnosis even if synthetic improvement is
incomplete. Require identical S393 and S390 control captures and scores.
Freeze all decisions from PCM before opening the reference manifests
and timing labels. Require fewer flips with no coverage loss on speeds,
no lost correct additions relative to each corresponding baseline,
no wrong or unsupported additions and the S390 gate in both cohorts.
Keep S341 byte-identical. Count abstentions separately. Reject on any
failure without tuning. Stop on integrity failure, preserve partial
outputs and repair only the fault. One worker, 3 GiB VM, 90 s child,
1800 s stage. No training, hardware or fresh acceptance claim.
