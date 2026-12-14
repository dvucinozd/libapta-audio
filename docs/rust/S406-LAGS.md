# S406 native lag competition

Parent c206eec. Host diagnostic on 94 S405 native deliveries, all
17 tempo-only and 77 grids. Keep unsupported charts separate, preserve
the seven tempo-only disputes and distinguish the two supported by
both offline models. Exposed development data only. No label inputs
to capture, training, threshold tuning, release or firmware changes.

Test whether the native lag winner suppresses a competitive reference
period before refinement. Instrument a private S350 harness via the
pinned S380 source. Record normalized correlation before and after the
existing prior on every integer lag 19–140. Positive local maxima
include endpoints, ties favor the first lag. Sort by descending score,
then ascending lag. Compare raw and weighted ranks. The tempo prior
can change ranking. A raw winner is not a proposed replacement.

Independently replay the native fundamental search at up to three
weighted peaks on the same windowed bins, without feeding any result
back. Use Rust search and refine_bin and the original rounded ±2.5%
bounds. Require exact first winner and refined millibpm parity with
S405, PCM identity, and S341 stdout parity across all 94. Freeze all
scores and searches before reference access. Use S405 clocks, labels
and model evidence. Report whether a reference is reachable to 1%
within the first search including ±0.5 bin interpolation, its best
local peak rank under the same geometry, and actual refined matches
in the top three. Geometric access is only a ceiling. Separate already
correct controls from disagreements. No rule selected from this audit.

Single worker, 3 GiB VM, 300 s build, 90 s per child, 1800 s stage.
Stop on integrity error, retain failed evidence and retry only after
repair. Keep per-track data private. No automatic tempo multiplication.

## Result at aceabbfbd07604d5651ad55f905227effc879485

The reference was outside the first scan even with interpolation and
1% tolerance on all 11 disagreements. Every one had an accessible
reference at a lower weighted local maximum. The first three actual
scans recovered six of seven disputed tempo-only references and one
of four disputed grid tempos. These are retrospective alternatives.
No automatic selection, phase recovery or new delivery was tested.

| Published BPM | Count | Raw first accessible | Weighted rank 1 / 2 / 3 / 4 | Actual refined matches at ranks 1 / 2 / 3 |
|---|---:|---:|---:|---:|
| Tempo only, agrees | 9 | 4 | 9 / 0 / 0 / 0 | 9 / 0 / 0 |
| Tempo only, disputed | 7 | 2 | 0 / 2 / 4 / 1 | 0 / 2 / 4 |
| With grid, agrees | 71 | 33 | 71 / 0 / 0 / 0 | 71 / 0 / 0 |
| With grid, disputed | 4 | 0 | 0 / 0 / 1 / 3 | 0 / 0 / 1 |

One tempo-only and two grid outputs on variable charts stay unknown.
Grid rows grade BPM only. Rank four is geometric access only, with
no frequency scan. Both dual-model-supported tempo-only disputes have
actual matches, one at rank two and one at rank three. The other five
disputed references lack dual support. S356 provided one tempo-only
dispute each at ranks two, three and four. S402 supplied one at rank
two and three at rank three.

The 125 BPM prior demotes two raw first accessible tempo-only peaks
but promotes five agreeing tempo-only and 38 agreeing grid references
into first-position access. The other five disputed tempo-only cases
already lack access at the raw winner. Removing the prior globally
would lose access on 43 of 80 matching controls. Raw counts describe
geometry, without a separate raw frequency replay.

Keep S341. Next isolate selection among the first three native peaks
on the host, comparing normalized spectral power and its stability
across quarters, including all agreeing controls. Freeze the evidence
before grading. Do not select by rank alone or automatically replace
a grid. Require separate transfer before porting. Extra host scans
did not use the target cancellation budget. P4 cost remains unknown.

## Reproduction

S405 environment and private empty directory. The synthetic driver
initially lacked a NumPy import. After correcting that driver, silence
and 120 BPM clicks reproduced control bytes before real capture.
189 tests passed. All 94 outputs matched the archived S341 bytes and
the S405 winning lag, score and first refined tempo. Two score runs
matched byte for byte. A separate calculation checked the prior on
every lag and first-scan access on all graded inputs. Build and capture
took 188.29 s at 299060 KiB peak RSS, scoring 4.39 s at 97764 KiB.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s406_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s406_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 7df79602dc6d15298f9e852b8cdc9f180ec9bdf84ff844ebfef9958ad5379bd6 |
| Scores | cd1b2938493da4191efa26cc7a19f6826b745b399c3234b340ee847dbf3ea3ed |
