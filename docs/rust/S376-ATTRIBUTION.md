# S376 local tempo attribution, 2026-12-14

Host development at 59dc556. Replay all 58 S356 abstentions from
[S375](S375-OCTAVE.md) using the frozen [S374](S374-TEMPO.md) source.
No new training, independent transfer, reserved data, firmware or
publication. All recordings were previously examined. Keep S341.

## Decision

Keep S341. Test evidence for a sustained tempo across distant parts
of a song before bridging gaps. Re-ranking alone has limited reach.
Do not use the fixed median unconditionally. The range of local DAT
slopes within any song was below 0.020 BPM. These labels cannot tell
us whether an actual performance changes tempo.

| Passing tracks | Low coverage (21) | Other unresolved (13) | Previously reachable (24) |
|---|---:|---:|---:|
| Original S374 path | 0 | 0 | 19 |
| Best single scale using labels | 0 | 0 | 24 |
| Per-window scale using labels | 0 | 2 | 24 |
| Also allow supported peaks | 0 | 3 | 24 |
| Also scale supported peaks | 0 | 4 | 24 |
| Also use rejected peaks and scales | 6 | 6 | 24 |
| Ideal supported windows only | 0 | 13 | 24 |
| Ideal gap fill plus scaled supported peaks | 14 | 6 | 24 |
| Median of observed rates without labels | 17 | 10 | 19 |

These are overlapping alternatives. The median can outperform a
local ceiling because it can reuse evidence from outside the window.
It retained all 19 original passes and matched 27 more DAT clocks.
It also returned a rate on all 12 remaining failures. One passing
median used only three overlapping observations.

* **Coverage.** Of 1593 windows, 657 lacked an estimate. Of these,
  303 touched an edge through 29 runs and 354 lay in 63 internal runs.
  None was below or equal to −60 dBFS. This identifies failure of
  periodic support without establishing that the audio has a clear beat.
  The rejected peaks contained a matching rate or octave on 301/657
  windows. Even perfect selection on supported windows alone could
  not pass any of these songs.
* **Selection.** Of 1031 windows, 49 lacked an estimate. The local
  path could match 682 after octave selection, rising to 773 with
  scaled supported peaks. A further 37 hits came from rejected peaks.
  Even using the reference for selection still left seven songs failing.
* **Continuity.** Across both unresolved groups, none of 1372 adjacent
  correctable pairs switched scale. Three of 38 pairs across gaps did.
  This comparison omits incorrectable intervals and cannot rule out
  changes inside them. All 4433 S356 windows were scorable.

### Contrast with previously seen material

The median lost 19 of 28 live passes, with no gains. Only 9/30 passed.
On the 122 live change windows the count of correct rates fell from
100 to 50. On the four MIDI abstentions both approaches passed one,
but on different recordings. A future host test should require
independent PCM evidence for the median in held-out time regions,
preserve variable-tempo paths and reject unsupported octave choices.
No new publication rule or board change follows from this audit.

## Method

Verify decoded PCM and exact S374 path parity, including missing estimates.
Freeze the original peaks, the same peak search below the evidence cutoff
of 0.10, stereo RMS and the median of observed path rates before reading
DAT labels. Score against the unchanged S374 local slope and coverage
criteria. Require exact agreement with every S375 baseline score.

Reproduce the 24 songs passing at some legal constant scale (half,
unchanged or double). Separate the remaining 34 by the S375 coverage
gate. For each scorable window, test the following nested alternatives
using the reference to identify a hit within 2%. Each row retains all
earlier options. No continuity, confidence or global agreement is
required for these optimistic ceilings.

1. Choose a legal scale separately for each available path value.
2. Add the three S374 peaks on supported windows.
3. Include their legal half and double rates.
4. Include the same peaks and scales on previously rejected windows.

Also test two idealizations separately. Mark every supported window
correct while leaving all gaps, or fill all gaps perfectly while keeping
step 3 on supported windows. Both use the same per-quarter constraints.
A gap is a run of missing estimates. Edge runs touch either file end.
Measure low energy over the full 12 s window using a −60 dBFS threshold.
An octave switch requires two consecutive individually correctable path
values needing different multipliers. Report pairs across a gap separately.

The fixed median comparison uses no reference to choose a rate and holds
it even across gaps. An empty path remains unknown. The reference itself
may favor a constant rate. Separately compare the same procedure with the
original paths on the 30 live and four supported MIDI abstentions.

## Replay

Use the S375 WSL environment, original replay inputs, S375 archive and
a fresh private directory. One CPU worker per stage, 3 GiB VM, 90 seconds
per decode and 1800 seconds per stage. Keep all per-track data outside Git.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s376_capture.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s376_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
timeout 1800 python "$tools/apta_s376_contrast.py" "$base" contrast.json
```

All 98 tests passed. Every original path and baseline score matched.
Main and contrast scoring reproduced all rows exactly. Capture took
207.83 s with 442852 KiB peak RSS, scoring 3.95 s with 55072 KiB,
and contrast 6.03 s with 76920 KiB.

| Private artifact | SHA-256 |
|---|---|
| protocol.md | 47d6e5c95c03d61cc1a5ff8b3292abde548513de39a1093ee8d83a81dd4ce70f |
| contrast.md | d12f5965a647a1240148492c77e2da3ed3bd5e25a378ee504c96bf87a9b8bef2 |
| capture.json | e4ab82f71a16e8ab469172236e65e33ec549716405ecbeeb8acd8d33cbe14aa8 |
| scores.json | 4fafee2e7d7ef859d9d8626125534cd2ed811d267a5c2aa0cc083e4a842e9f9e |
| contrast.json | c73d0f0b96f1f66212273cea611771e9d3eb2dbf5208ef98b8d3094b25c86606 |
