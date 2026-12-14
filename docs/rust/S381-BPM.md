# S381 single BPM on S341 abstentions

Host development screen at parent 49e578f. The frozen rule passed on
previously studied data. It recovered only 2 of 58 missing full-song
results. Require an independent transfer test before any integration.
Keep S341 unchanged. No grid, phase or meter claims.

## Decision fixed before scoring

Reuse the [S380](S380-ENVELOPES.md) native envelope branch with the
Python local tracker. Only the final decision is new Rust. Preserve each
existing S341 publication byte for byte in the paired comparison.
The Rust probe only receives frame counts and numeric windows.

* Require 8 to 197 windows. Score observed quarter-BPM rates by summing
  4 for a path match plus 3, 2 or 1 for the best matching peak per
  window within 1%. Break ties toward lower rates. Refine by the median
  of matching path estimates.
* Require 85% path agreement and 65% first-peak agreement across all
  windows. Each temporal quarter needs 70% path agreement and a matching
  median within 0.5% of the refined rate. Missing windows count against
  support.
* Reject half or double tempo within 40–300 BPM when first in at least
  10% or among three peaks in at least 60% of windows. Reject another
  rate over 3% from the initial winner scoring at least 60% as much.

Require at least one correct S356 addition, zero wrong or ungradable
additions and unchanged prior publications. Use 1% tolerance against
modal PQTZ BPM on S356. Live and supported MIDI require both 1% agreement
with the fitted global clock and S374 local agreement for a constant rate.

## Results

| Set | Preserved | Missing before | New correct | New wrong or unknown | Missing after |
|---|---:|---:|---:|---:|---:|
| S356 full songs | 61 | 58 | 2 | 0 | 56 |
| Candombe | 4 | 30 | 0 | 0 | 30 |
| Music | 13 | 5 | 0 | 0 | 5 |
| Baby | 14 | 6 | 0 | 0 | 6 |

Full-song correct BPMs rose from 58 to 60 of 119. Both additions
matched exactly at 114 and 100 BPM. Three earlier errors remain.
First rejection reasons on the other 56 were path support (31),
octave ambiguity (9), first peak (7), drift (6) and quarter coverage (3).
Seven unsupported MIDI references received no proposal.

A plain path median recovered 43 correct full-song BPMs but added 15
wrong ones. It also found both accepted rates. This screen therefore
demonstrates selective abstention, with no evidence of improved estimates
over the median on the accepted pair. Freeze the rule and compare both
methods on unseen full songs with independently checked clocks, including
half and double tempo cases. Keep the same safety gate.

## Reproduction

Use the S380 environment and private base with an empty output directory,
one worker and a 3 GiB VM cap. Set tools to the absolute tools directory.

```sh
rustc --edition 2021 --test "$tools/probes/apta_s381.rs" -o tests && ./tests
rustc --edition 2021 -O -D warnings "$tools/probes/apta_s381.rs" -o candidate
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
python "$tools/apta_s381_capture.py" "$base" ./candidate capture.json > digest
python "$tools/apta_s381_score.py" "$base" capture.json "$(cat digest)" scores.json
```

Two Rust tests and 115 Python tests passed. Repeating capture and scoring
reproduced all 191 rows. Capture took 1.60 s and scoring 7.67 s using
cached inputs. No device timing or memory qualification.

| Private artifact | SHA-256 |
|---|---|
| Decisions | ece28926274fa5ea61557e5d5adf9398206c09fbede5991fc9658e9fac998fb7 |
| Scores | dd57f9e9a4d9bb90a4cab52c725f44624af46a461b9743de4751e4dfa5f30b9d |
