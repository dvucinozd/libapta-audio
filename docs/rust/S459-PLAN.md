# S459 · Harmonix binding preflight

Parent 0278bf7eba6516d7f776ff7a9210be6471740ab8. Exposed development
metadata only. S458 triple entries, separate control artists, S458
cyclic and span requirements. Match normalized artist and title or
both in filename, duration within 5 s. Require control BPM within 10%
and duration within 20% of target. Prefer smallest relative BPM error,
then closest duration. Report missing inputs explicitly. Never infer
master identity or a musical grade from filenames or duration.

Before running S341, test alignment tooling on the available unmatched
4/4 candidates as a separate preflight. Compare S341 audit broadband
flux at 10 ms hop against annotation pulses over three equal time
thirds, independent ±5 s offset search. Require at least 16 events per
third, centered correlation >=0.10, margin >=0.02 over alternatives
more than 50 ms away and offset spread <=30 ms. No rescaling, choosing
a metrical alias or using detector output to adjust labels. Treat these
as diagnostic screens only. Check matching edition, start, duration,
duplicates and prior exposure separately. Keep incomplete pairs
ungraded and report uncertainties. No training, firmware or reserved
holdout. Synthetic checks before audio, single worker, 3 GiB VM, 1800 s
per run. Freeze source, repeat aggregate and keep source data private.
