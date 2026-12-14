# S400 local change audit

Parent 553f626. Exposed host development only. Can a sustained competing
clock explain a variable S386 map passing S399? Replay all 163 S398
window records, S399 decisions and grades. Preserve 73 S341 outputs
and every abstention. No new estimates. Use only audio-derived numeric
windows and the S399 proposed rate. For diagnosis on abstentions take
the first S398 candidate when present. No reference-driven routing.

A 12 s window is contrary if path and first peak agree within 1% of
the path while none of the path or three peaks supports the proposal
within 1%. Require two consecutive contrary windows (3 s hop) to
withhold an S399 addition. Empty windows break runs. No new tempo or
octave correction. Require withholding the one unknown while keeping
all ten correct additions. Report shadow flags on all four variable
charts. Reject on any failure without retuning.

Freeze decisions before grading. Recover explicit S386 tempo changes
only for timing diagnostics, keeping the S386 variable grade. Clip each
step to the audio interval, count from first point through file end.
Use consecutive verified S356 DAT beat intervals with no extrapolation.
Compare proposal or diagnostic clock with active reference within 1%.
Measure total and longest continuous disagreement, window centers in
disagreement, complete 12 s spans and local audio support. Keep uncovered
time separate. No human pulse, global label replacement or grid claim.
One worker, 3 GiB VM, 90 s child and 1800 s stage limits. Preserve
failures, retry only integrity repairs. No training, hardware or release.

## Result at 91fab8466e0708bb26dc87f7d3c149f557293a1d — reject

| Prior group | Count | Veto flags | Actual outcome |
|---|---:|---:|---|
| S341 outputs | 73 | bypass | unchanged |
| S399 abstentions | 79 | diagnostic only | unchanged |
| Correct stable S386 additions | 3 | 0 | 3 retained |
| Correct S356 additions | 7 | 3 | 4 retained |
| Unsupported S386 addition | 1 | 0 | still unsupported |

No veto on any of the four variable maps. All ten correct additions
agreed within 1% throughout their covered reference intervals. The three
false vetoes involved 25 contrary windows with path deviations of only
1.06–1.70% from the proposal. This compares estimates to DAT timing,
not independent proof of constant performance tempo. Uncovered audio
on the ten controls was 0.11–0.83 s per track.

The three variable abstentions had 5.57–9.65 s total disagreement with
their first candidate and no continuous disagreement longer than 9.65 s.
None contained a complete 12 s contrary reference window. All seven
affected window centers still supported the proposed level and none
supported the instantaneous reference. Audio before the first timing
point across all four variable maps was 0.23–5.17 s per track.

### Separate octave disagreement from change duration

The unsupported proposal disagreed with the reference over its entire
238.79 s of coverage. Counting this as continuous tempo change would be
misleading. Exploratory timing breakdown by longest total chart rate
shows a 2:1 relation for 217.945 s (91.27% of coverage). The remaining
20.845 s comprise a stepped slowdown and a slower ending. This is a
chart description, not a verified acoustic tempo or a replacement grade.

Five window centers fell in that ending, three windows entirely within
it. No center had a path or peak within 1% of its local chart rate.
The tracked path supported the proposal on 77/78 windows, including
three of the final four. The first peak supported it on 74/78 and
none of the final four. In all four the path and first peak diverged,
so the veto demanding their agreement could not fire. The path is
temporally smoothed. The first peak alone does not establish a reliable
new rate. Preserve S399 rejection. Next test shorter audio windows and
unsmoothed local evidence independently of the global path, checking
all four maps and ten controls without optimizing for a specific ending.

## Reproduction

Use the S398 environment and a private empty directory. 174 tests
passed. S399 decisions and grades matched. Both S400 stages reproduced
byte-identical results. Capture 1.46 s (44700 KiB peak RSS), scoring
5.25 s (64920 KiB). No firmware or hardware run.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s400_changes.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s400_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

For the exploratory breakdown use chart() spans, sum duration by rate
and repeat extent() with the longest-duration rate for comparison only.
Keep the original audio flags and grades. Compare each window's first
two entries with the original proposal via near().

| Private artifact | SHA-256 |
|---|---|
| Capture | 6bebdc35b4d20f1939e3906877a2a8a3c8f2555b46fd9f2ed32d5f5ae5508bae |
| Scores | 4bab477ec73ec335c8162531e61c60800e8923a2084da683808138cc18bf25bf |
