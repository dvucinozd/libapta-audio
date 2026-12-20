# S459 · Supplied recordings replayed, binding unresolved

[Plan](S459-SUPPLIED-PLAN.md) · [Results](S459-SUPPLIED-RESULTS.json) ·
[Initial control search](S459-BINDING.md)

Two complete user-supplied MP3s were independently decoded and replayed.
S341 emitted zero final BPMs, grids and raw meters. This is a coverage
result on the supplied audio. No aligned event scores, tempo accuracy
or release conclusion. Preserve S341 and beat-only delivery.

Both recordings had ambiguous offsets in the first third. All six
thirds were inspected. Both offset spreads exceeded 30 ms. One
recording also exceeded the five-second duration tolerance. The edition
and constant alignment remain unverified. No offset adjustment, time
stretch or label-based correction. No matching 4/4 controls.
Neither decoded PCM hash occurred in the checked 1217 historical entries
(S453, S446 and the S458 chart inventories) or in the other input.
Alternate encodings, performer overlap and other prior exposure remain
unknown. Do not equate failed binding with a defective annotation.

After freezing the results, an exploratory replay with the S452 executable
pinned by apta_s455_capture.EXE reproduced both stdout records exactly.
Both initial and harmonic searches rejected both phase candidates on
each track. On the first quarter of the fallback, one peak was at the
search boundary and one failed the energy check. No S341 threshold
was changed. Terminal checks alone cannot identify the musical cause.

## Reproduction

Source 6ad407816a1b50d28af8492cd8b5d5b06f082a3b, S459 WSL environment,
Python 3.12.3, FFmpeg and the S341 frozen control. Use the private
two-line GNU sha256sum manifest of absolute MP3 paths, in original
order. Keep this manifest, third offsets and per-recording outputs private.
Use an empty output folder with the manifest and original sources.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
digest=169adc10370187afdf16bc3380c6dfb47210ed286dff4b21691eaf8a90ce098d
for suffix in '' -2; do
  for mode in check replay summary; do
    timeout 1800 python "$tools/apta_s459_supplied.py" "$base" "$mode" "$digest" "$mode$suffix.json"
    if test -n "$suffix"; then cmp "$mode.json" "$mode$suffix.json"; fi
  done
done
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Byte-identical checks, raw captures and aggregate outputs. Check times
11.31/12.93 s, replay 8.06/5.48 s, aggregate 1.02/1.01 s. Maximum
240824 KiB RSS. Aggregate SHA-256
`7362cb28070809bb472ac5efa5322b179c92e1499712e73448e92d14d2e82d83`.
326 tests passed. No firmware or hardware work.

## S460 proposal

Diagnose abstention directly from PCM on the two supplied recordings.
Compare local tempo candidates and phase support across consecutive
windows to distinguish unstable pulse, competing rates and weak
onsets. Include known covered controls, keep diagnostics independent
of Harmonix labels and preserve exact S341 outputs. Keep the S459
accuracy gate open pending independently verified alignment and controls.
