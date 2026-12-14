# S377 held-quarter tempo support, 2026-12-14

Host development at 0d98888. Use all 191 previously seen recordings
from [S375](S375-OCTAVE.md) and its frozen S374 paths. [S376](S376-ATTRIBUTION.md)
motivated testing a constant rate only where distant audio supports it.
No training, fresh acceptance data, phase, beatgrid, firmware or change
to the default S341 delivery. All raw artifacts remain outside Git.

## Result

Reject activation. All 92 S341 outputs stayed byte-identical. Of 99
abstentions, 92 had supported references. Eight S356 recordings gained
a local tempo pass and no supported S374 pass was lost. Six filled
recordings still failed and three more had no reliable reference.

| Supported abstentions | Tracks | S374 path passes | Median passes | S377 passes | Filled tracks | Correct filled windows |
|---|---:|---:|---:|---:|---:|---:|
| S356 | 58 | 19 | 46 | 27 | 19 | 115/137 |
| Candombe | 30 | 28 | 9 | 28 | 4 | 5/15 |
| MIDI controls | 4 | 1 | 1 | 1 | 0 | — |

Among supported recordings, 53 retained the original local path
(14 failures), 23 received fills (6 failures) and 16 were withheld.
Among seven unsupported MIDI clocks, three paths were filled, three
retained and one withheld. These are diagnostic decisions only.

* Of five failed S356 fills, two added only correct estimates but
  retained enough pre-existing errors to fail. The other three added
  22 incorrect estimates. Nine were half tempo and eight double tempo,
  each on a recording with four confirming quarters. Five were other
  errors. A stricter four-vote requirement cannot fix the octave issue.
* On live material, two recordings accounted for all ten wrong fills.
  One still passed the overall and quarter gates despite all three
  added estimates being wrong. Track pass counts hide such errors.
* Four and eight cycles of a double-rate hypothesis are two and four
  cycles of the true rate. A half-rate hypothesis similarly checks
  eight and sixteen cycles. Recurrence at these distances alone cannot
  identify the musical beat. A stable overall rate also does not
  establish the local rate inside a gap.

Next measure support for individual beat positions and their competing
subdivisions, including local evidence on both sides of each gap.
Keep unsupported gaps unknown. Require window-level error reporting
alongside the track gate, with no change to S341.

## Method

Bypass every nonempty S341 result including BPM-only deliveries. On
the remaining paths use the median of observed local rates. Require
at least six estimates with at least 70% within 1% of the median before
checking audio. Keep these full-path eligibility checks separate from
the held-quarter test. The complete decision is not blind to that quarter.

Split verified stereo PCM into four non-overlapping pieces. Recompute
flux separately within each piece so no analysis frame crosses a split.
Reuse the S374 raw peak search on full 12 s windows stepped by 3 s
within each piece. For each held quarter take the median of supported
winners from the other three only, requiring at least four windows
from at least two pieces. Require agreement within 1% of the full
median. On the held audio scan ±4% around that estimate in 0.25%
steps. Average normalized broadband flux autocorrelations at four
and eight cycles using linear interpolation. Confirm only if the
peak reaches 0.10 within 1% of the estimate.

Three or more confirming quarters permit filling missing windows with
the full median. Never overwrite an observed rate in a filled path.
Otherwise retain the unmodified path if estimates cover at least 80%
of all windows and 70% of each quarter. With less coverage, withhold
the full fallback. A retained path can still have unknown windows.

Freeze before reading references. Use the unchanged [S374](S374-TEMPO.md)
local score. Require at least one new S356 passing recording, no failing
or unscorable filled recording, no lost supported path pass, at least
28 live passes and exact S341 preservation. Report retained errors
separately. A passing track does not imply all filled windows are right.
DAT clocks favor constant rates. No unsafe or unverified addition is
eligible for product publication.

## Replay

Use the S375 WSL environment, original audio and frozen archives.
Set a fresh private destination. One worker, 3 GiB VM, 90 seconds per
decode and 1800 seconds per stage.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s377_stability.py" "$base" capture.json > capture.log
timeout 1800 python "$tools/apta_s377_score.py" "$base" capture.json \
  "$(tail -1 capture.log)" scores.json
```

All 103 tests passed. Capture took 160.09 s with peak RSS 233064 KiB.
Scoring took 8.37 s with peak RSS 78736 KiB. Repeated scoring of
the frozen decisions reproduced all 191 rows exactly.

| Binding | SHA-256 |
|---|---|
| Private protocol | 324a733db7c5fcece1d1b4acd08541cc1e1f3622d6ad498ce641c9c67c6914ed |
| Candidate | 11342a6fc3504ddfc0ed5ddff2180496a0d5899216780478925e59106a930f48 |
| Private capture | f1189ba8d3ef1b842f55519f03fdd8d7244f02390099b6dad47f9d3d43a32813 |
| Private scores | 704d780f60026e49bf63caa66d9b9ed16814b1cd3447b97f1e6903ff72fa7daf |
