# S449 · DJ anchor provenance and paired PCM pulses, 2026-12-20

[Plan](S449-PLAN.md) · [Results](S449-RESULTS.json) · [S448](S448-PULSE.md)

**Close this phase heuristic.** In 35 of 45 passing controls broad and
bass onset strength could not pick the same phase throughout. No disputed
grid consistently favored midpoints. Keep the 45 passing and five disputed
DJ grid grades, the S341 detector and native beat-only policy unchanged.
No training, fresh acceptance, firmware or board activity.

## Provenance

Baseline b905321, capture and protocol 539e09e. Matched all 60 canonical
WAV SHA-256 values and opaque IDs to the archived provisional Rekordbox
table and checked full stereo 48 kHz frame counts. The HTML generator
used the provisional tempo and converted its downbeat frame to seconds
rounded to milliseconds. The saved verification CSV retained those two
numeric values on 60/60 tracks, including all five disputes. The archive
cross-check was added after the initial HTML-to-frozen audit. All original
downbeat positions equalled the exported, staged and frozen PCM frames
exactly. Stage and freeze periods reproduced the original conversion
from exported BPM (six decimals, then nine significant digits).

This rules out a conversion shift along the audited chain. It does not
test the upstream mapping from an earlier encoded source to canonical
PCM. The frozen manifest records owner listening verification. Unchanged
values cannot distinguish a confirmed prefill from a separately measured
identical value. Treat these labels as one source of timing evidence.
The rest of the track is a projected clock, not individually labeled beats.

## Evidence

59 tracks were eligible. Frozen S429 scores reproduced. The nine without
grids were excluded from phase comparison. The original annotation was
within 0.10 beat of the actual S341 midpoint on four disputes, and within
neither tolerance on the fifth. S448 midpoint F1 measures the whole song
at 70 ms with quarter gates, so passing that test need not imply proximity
at this single, tighter anchor. Among controls 44 anchors matched an
S341 beat and one matched neither phase.

| Comparison | Group | First | Second | Unknown |
| --- | --- | ---: | ---: | ---: |
| Single annotated beat | 45 controls | 17 | 5 | 23 |
| Single annotated beat | 5 disputes | 2 | 1 | 2 |
| 16 nearby pairs | 45 controls | 17 | 5 | 23 |
| 16 nearby pairs | 5 disputes | 0 | 2 | 3 |
| Four quarters agree | 45 controls | 10 | 0 | 35 |
| Four quarters agree | 5 disputes | 2 | 0 | 3 |

For single and nearby tests first means the reference phase, second the
intervening phase. For whole tracks first means S341, second its midpoints.
Unknown includes band disagreement or inconsistent quarters. Identical
control totals for the first two tests mask different individual votes.
For example, only six controls support the first phase in all three tests.
The JSON combination keys follow anchor proximity / direct / nearby / full.
These diagnostics use the same audio as S341 and cannot supply independent
ground truth. Do not shift, suppress or regrade beats using this rule.

## Reproduction

Use the S446 WSL venv and private base, labels, audio and absolute tools
paths. Set original to the archived provisional CSV, export_csv to the
owner verification CSV and html to the original verification page. The
scorer binds the private inputs and both preparation scripts by hash.
Use a fresh private working directory and retain envelopes outside Git.

~~~bash
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$tools"
ulimit -v 3145728
timeout 1800 python "$tools/apta_s449_capture.py" "$base" "$audio" envelopes
digest=$(sha256sum envelopes/manifest.json | cut -d' ' -f1)
for name in final repeat; do
    timeout 1800 python "$tools/apta_s449_score.py" "$base" "$labels" "$html" \
        "$export_csv" "$original" "$digest" "$name.json"
done
cmp final.json repeat.json
cmp final.json "$tools/../docs/rust/S449-RESULTS.json"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
~~~

Capture 259.96 s, peak 501508 KiB RSS. Final scores 5.35 and 3.32 s,
peak 58476 KiB. Both identical, reproducing the initial report apart
from the added original-frame count. 291 Python tests passed.

| Artifact | SHA-256 |
| --- | --- |
| Frozen envelope manifest | 0ab3da2f8bcf0dfdb1f17926e242adcb47e95cbb2c34d947bb5bd7f97f642eb1 |
| Initial aggregate | 734dab8a53fe32e9e2de97f3d149b968bbde60e4d1cef6f8d750808364d8ab7a |
| Final aggregate | d316a70270eb26ee04f122eda7f19ebd4732a6c135c2e5ab9c7ce079d2454008 |

## S450

Separate meter numerator from bar start on the host. Inventory independent
real 3/4 and 4/4 annotations, source alignment and overlap before any
candidate. Both S446 full-song sets are 4/4. Use the 11 aligned bar
controls and 18 ordinal disputes only for development regression. Preserve
all delivered pulse timestamps. Avoid repeating S431 quarter voting or
using a global rotation. Withhold native numbering pending evidence.
