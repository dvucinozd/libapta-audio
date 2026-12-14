# S405 native decision and quiet-pair audit

Parent 771a71c. Diagnostic only on exposed development material.
No change to the checked-in Rust analyzer, thresholds, reference grades,
firmware, training or holdouts. Test whether the seven disputed native
tempo-only outputs share a decision branch, and whether S404 lost
proposals at ranking or at a specific S399 vote requirement.

Use pinned S403 inputs, all 94 native deliveries (17 tempo-only and
77 grids) and 19 S404 pairs in archive order. Rebuild the private S350
harness with S380 source checks. Instrument only a temporary Rust copy.
Record lag winner, fundamental and harmonic decisions, phase ambiguity,
quarter periods and terminal failure site. Check stdout against the
frozen S341 executable on every version and archived raw on originals.
Retain timing-neutral S404 attenuation, PCM hashes and both S404 routes.

For both versions of every pair replay S398 and S399. Record ranks,
quarter sizes, first votes, weighted scores, winner, rival and all failed
conditions in the first rejecting quarter. Check proposal identity
against choose. Separate lost rank (no candidate within 1% of original)
from surviving candidate with failed consensus. For surviving cases
compare first-peak votes in windows touching the dip versus other
windows. Keep original results even if the new route bypasses voting.
For attribution only, independently replay changed windows with the
original candidates and original windows with the changed candidates.
Neither replay changes the decision. Synthetic compilation and parity
checks overlapped model capture, one worker per stage.

Freeze predictions before scoring. Recheck S356 DAT on identical PCM
and stable S386-style charts on bound MP3 packages. Retain variable
maps as unknown. Report branch and rank by outcome and distinguish
existing tempo from new proposals. Cross-check all nine S356 tempo-only
outputs with frozen S379 events. Use the same S366 offline estimators
and S379 quarter stability, coverage and 1% dual agreement on all five
S402 tempo-only outputs, including one unsupported map. Models see
only PCM. Training overlap is unknown. Model agreement is supporting
evidence, never a replacement label. No tuning on this set.

One CPU worker, 3 GiB VM, 90 s decode or analysis child, 300 s build,
1800 s per stage. Stop on any pairing, replay or integrity failure,
preserve artifacts and retry only after repair. Keep private details
outside Git. If no branch isolates errors from successes, reject a
branch-wide veto. No deployment decision from development counts.

## Findings

Keep S341 unchanged. All 132 traced executions matched the original
control bytes (94 prior outputs and 19 pairs). All 113 unmodified
versions matched the archived raw deliveries. Both versions of every
pair reproduced the S404 PCM and route. No new firmware measurement.

| Native path | BPM agrees | Disputed | Unknown |
|---|---:|---:|---:|
| Grid | 71 | 4 | 2 |
| Ambiguous phase on first pass | 1 | 3 | 0 |
| Harmonic retry, resolved phase | 5 | 2 | 0 |
| Harmonic retry, ambiguous phase | 0 | 2 | 1 |
| Native quarter agreement | 3 | 0 | 0 |

This table grades BPM only. Native quarter agreement is the Rust
fallback in spectral_grid.rs. It is distinct from S399 window votes.
Neither a ban on ambiguous phase nor disabling harmonic retries would
preserve the correct tempo-only results. The ambiguous retry subgroup
has only two graded cases. It cannot explain the other five disputes.

The three DAT and four stable chart disagreements persist on verified
PCM. S379 checks on identical decoded samples support the reference
alone on one DAT and one chart. One DAT has split or inconclusive
votes and four cases fail the dual stability requirement. No dual
support for the disputed native BPM. Preserve the seven disagreements
without assigning seven confirmed musical errors. Both models support
five of the six agreeing DAT controls. The other control lacks evidence.
The three matching S387 tempo-only cases had no model run.

### Paired attribution

All four correct proposals lost during attenuation still had the
original rate within 1% at rank one. The same candidate won the first
failing quarter, which overlapped the dip in every case. Three first
failures were in quarter two and one in quarter three. Two failed the
first-peak count alone, one the score margin alone, and one both.
Each count failure was short by one first vote. At the original rate
seven first votes disappeared, all in windows intersecting the dip.
These are overlapping windows, not seven independent observations.

With the original candidate list and changed windows, three of four
still failed. With original windows and changed candidates, only the
other case failed. Thus three losses depend on changed peak evidence
and one on candidate refinement. The original half-tempo mistake
also disappeared on a margin failure. Relaxing the margin risks
restoring it. Do not tune the constants on these pairs.

### Retrospective checks and next decision

The aggregate report also checks the initial lag rate (5625/lag) and
first refined frequency. Both already differ from the reference by
more than 1% on all seven disputed tempo-only outputs. The published
tempo stays within 1% of the first refined frequency on all seven.
The initial lag is quantized. The stronger evidence is that the
disagreement survives refinement before phase selection. Four ratios
of native to reference are within 1% of 2/3, one each of 3/4 and 4/3,
and one outside those groups. These ratios are post-score observations,
not a correction rule.

In the candidate-sensitive loss, substituting only the original first
rate restores voting. Restoring only rivals does not. In secondary
checks the changed S399 proposal and the new S341 bypass on attenuated
audio both remain within the original reference tolerance. A changed
route is not automatically a wrong tempo.

Next trace the native lag scores and competitive peaks before the
narrow frequency scan on controls and disputes. Determine whether the
reference period is absent, under-ranked, or excluded by search width.
Separate corroborated disagreements from unresolved labels. Preserve
reference isolation, expose no new tempo output, and require independent
evidence before any correction. No automatic 3/2 multiplier.

## Reproduction

S402 WSL setup with S366 dependencies and the S350 private harness.
Use an empty private folder. The model stage needs a temporary mounted
Windows directory for the original decoder. Model capture used 2b33db8.
The native trace and scoring used ed122e1 with ruzina-apta 05927a0c.
All analyzer edits exist only in the temporary probe. The checked-in
S404 reader defaults to the same proposal subset.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=131072
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s405_models.py" "$base" features /mnt/d/AI/LIBAPTA/outputs
timeout 1800 python "$tools/apta_s405_models.py" "$base" events
LC_ALL=C sha256sum events/*.json > frozen.sha
timeout 1800 python "$tools/apta_s405_trace.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s405_score.py" "$base" capture.json "$(tail -1 log)" \
  "$(sha256sum frozen.sha | cut -d' ' -f1)" scores.json
```

187 tests passed. The staged harness reproduced S341 bytes for synthetic
silence and regular clicks. An extra seeded replay matched S399 decisions
on 1,000 synthetic window sequences. Beat This! final0 and madmom
used S366 weights. Features took 315.05 s at 1821732 KiB peak RSS,
event decoding 13.08 s at 1752480 KiB. Native build and capture took
286.79 s at 293592 KiB, scoring 5.35 s at 101184 KiB. Two scoring runs
matched byte for byte. Run `python "$tools/apta_s405_report.py" "$base"`
in the same directory for the retrospective checks.

| Private artifact | SHA-256 |
|---|---|
| S402 model event manifest | 9761b88cfc033b2f9132b23f9b0d2068120215002ae686615a481219136c555f |
| Trace executable | 50a80ab131a1ee21b58fff0e50a04fcb4ff60e584b962c06c950ee081212ba50 |
| Capture | 68e3b9178192ae68bb5eab807c932a68587c3016e4b42bfdd129040ff05990d6 |
| Scores | 5aa706f6ba04b8e4cf70d2b2eeb57a93c7ef3a288bcbabda07f816c971daf2e5 |
