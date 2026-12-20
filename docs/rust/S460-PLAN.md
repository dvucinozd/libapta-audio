# S460 · Local pulse and phase support on the supplied audio

Parent cae382535881b0430d871d64ab67be1ecc64d8be. Diagnostic only.
Use both S459 supplied files and the first two distinct passing S446
DJ grid controls in archive order. Verify existing S446 control status
separately. Never use Harmonix labels or feed references to detection.
Check PCM, S341 stdout, S380 native bins and S452 trace identity.
Keep user recordings, detailed traces and source-specific output private.

Use unchanged S380 local estimates (12 s windows every 3 s, no padding).
Measure missing evidence, strongest peak agreement with S341 initial
refinement within 2.5%, coverage by any of three local peaks, changes
over 2.5% between adjacent winners and between smoothed path rates.
Count strong competitors when another separated peak scores at least
90% of the top including S374 prior. Report path range and median privately.

At the first S341 refined tempo and independently at each S380 path
rate, fold both onset bands in each window with S341 linear cell
interpolation, seven-tap smoothing and per-band normalization. Use
double precision, compare strongest peak to 1.2 times mean, flag
ambiguity if a second local maximum at least 0.2 cycles away reaches
90% of it. Compare adjacent supported maxima at the midpoint between
window centres using wrapped phase, mean period and 50 ms tolerance.
Also compare windows 12 seconds apart to expose overlap effects.
Do not bridge missing or weak endpoints. Compare absolute and relative
failures from exact S452 full-track phase checks. No change to S341
thresholds or output. A stable path is not a verified beat or tempo.

Synthetic preflight, clean committed source, one worker, 3 GiB VM,
1800 s per stage plus S382 process caps. Repeat capture and reporting
byte for byte. Fail closed on integrity problems. Allow only documented
technical fixes. No tuning, transfer, holdout, hardware or release claim.
