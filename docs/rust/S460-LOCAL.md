# S460 · Local tempo and phase support

[Plan](S460-PLAN.md) · [Aggregate results](S460-RESULTS.json) ·
[S459 supplied audio](S459-SUPPLIED.md)

**Keep S341 unchanged.** On the two supplied recordings, the initial
whole-track rate has little local phase support. The S380 path restores
a pronounced peak in many windows. Even among strong endpoints, only
half the comparisons 12 seconds apart agree within 50 ms. This leaves
both the beat phase and its continuity unresolved.

## What failed

Both full-track S341 outputs still abstain. S452 traces show eight
first-quarter candidate failures across two tracks, two rate searches
and two phases. All eight hit the absolute 1.2 floor. Each had a peak
nearby. The fallback stopped at the first quarter edge on one recording
and the energy gate on the other. Reducing the floor would admit weakly
supported phases. The local comparison below uses the initial refined
rate, before the harmonic retry.

| Diagnostic | Supplied | Passing DJ controls |
| --- | ---: | ---: |
| Complete 12 s windows | 154 | 291 |
| Missing S380 evidence | 11 | 0 |
| Top local peak near initial rate | 0/143 | 213/291 |
| Any of three near initial rate | 32/143 | 291/291 |
| Strong competing rate | 48/143 | 241/291 |
| Adjacent top changes over 2.5% | 19/135 | 21/289 |
| Adjacent path changes over 2.5% | 0/135 | 0/289 |
| Strong phase at initial rate | 1/154 | 291/291 |
| Strong phase at local path rate | 115/154 | 291/291 |
| Ambiguous among strong local phases | 40/115 | 13/291 |
| Local phase within 50 ms at 3 s spacing | 91/102 | 287/289 |
| Local phase within 50 ms at 12 s spacing | 44/88 | 277/283 |
| Initial phase within 50 ms at 12 s spacing | 0 eligible pairs | 275/283 |

Windows overlap by 9 s at the shorter spacing. At 12 s the paired windows
do not overlap, though successive comparisons share evidence. Only pairs
with two supported endpoints count. The comparison extrapolates each
endpoint to the common midpoint at its own rate. It does not integrate
intervening tempo changes. Phase errors can include rate error, competing
peaks and drift. S380 smooths transitions and resets across missing
windows, so zero large path jumps cannot establish constant tempo.
Rate competition alone is common even in controls. Missing counters
mean zero. The controls are positive examples from S446 with passing
projected DJ grids, not edition-matched or meter-matched controls.

No Harmonix events entered the analysis. No BPM accuracy, grid accuracy
or release conclusion follows. The S459 alignment and matched-control
requirements remain open. No model training, hardware trial or firmware
change. The separate [S380](S380-ENVELOPES.md) and [S381](S381-BPM.md)
transfer limitations still apply.

## Reproduction

Source 1a5fe2567fde479f613e12e3915ef12073fd3426. Use the private S459
WSL environment, S446 DJ files and frozen DJ labels. The control selector
exports only PCM digests. Both probes matched archived S341 stdout on
all four tracks. The local fold uses double precision and all 12 seconds
per window. Exact native rejection checks come from S452 separately.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$tools/apta_s460_controls.py" "$base" "$labels"
digest=10b08432e2fd8b95c2fb3e5caf4a8f870bf97ac2b2cc227adf2d9de79011a53b
for i in first repeat; do
  timeout 1800 python "$tools/apta_s460_local.py" "$base" "$audio" "$digest" "$i"
done
cmp first.json repeat.json
cmp first-summary.json repeat-summary.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Private captures SHA-256 `1916016cd76271ce9b273bd79a077cb53a591c88d9561e8af231fe60bfc993af`.
Reports SHA-256 `f950f84dd706fa2ecec1d280b64a2e576da4560546401cab2c868d7a72cb3e3e`.
9.28 and 8.46 s, maximum 264084 KiB RSS. All 329 tests passed.

## S461 proposal

Use the frozen paths to integrate local rates between window centres
and compare observed phase advance against that prediction. Pair with
the S460 midpoint check on identical supported endpoints with no gaps.
Separate ambiguous and unambiguous endpoints and count residuals near
half a cycle. Check both DJ controls. This can distinguish the effect
of tempo interpolation from persistent phase errors without fitting
reference labels. No automatic phase flips or grid publication.
