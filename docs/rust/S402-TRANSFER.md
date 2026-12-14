# S402 frozen 12 s transfer

Parent 3bd0c5ce. Host diagnostic only, outside formal holdouts. No
training, promotion, grid change or S341 rerouting. Keep all media,
identities, maps and per-song data private.

Use the first 80 distinct eligible artist IDs from cached osu! Featured
Artist listings ordered by SHA-256 of the package URL. One 2–7 minute
catalogue entry per artist. Screen previous S386/S387/S390 artist IDs
and names and S356 path names. Check decoded PCM hashes for overlap.
This cannot rule out aliases, guest credits or alternate masters.
Inspect package formats and chart coverage before capture. Keep all
valid single MP3 plus single chart pairs, ignoring artwork and video.
Templates are timing proxies, not verified musical truth.

Run S398 and S399 unchanged. Keep S341 outputs byte for byte. Test a
veto only on new S399 proposals. For timing diagnostics only, also
inspect bypassed songs and abstentions using the S398 top rate when
there is no proposal. Freeze S401 inspect at 12 s, hop 1 s, five
consecutive contrary centers, unchanged octave tolerance and silence
handling. Save predictions and hash before scoring.

Score stable additions with S386 (1% tolerance, no octave credit).
Variable maps remain unsupported. Report S401 timing and separately
count contiguous intervals at least 5% below the longest cumulative
rate after it first appears, lasting at least 12 s. Require a flagged
center inside the interval for a hit. For steady controls mark internal
four-second PCM intervals at least 12 dB below both adjacent eight-second
means in stereo power, one-second steps, both neighbors nonzero.
Distinguish flags anywhere from centers inside a quiet interval.

Stop on any lost correct addition, surviving wrong or unsupported
addition, or missed sustained slowdown. Require actual eligible slowdown
and quiet correct controls before considering Rust. Shadow detections
cannot satisfy these gates. No threshold changes on this set.

## Result at 72467d4cbf251a9107e65034e2f873263569e199

Reject promotion. All 80 packages had distinct catalogue artist IDs
and display names. Two OGG packages were outside the MP3 protocol.
All 78 decoded inputs were unique against each other and the S398
and S390 captures. Probe stdout matched S341 for every song.

| Route | Steady | Variable | Steady flags | Variable flags |
|---|---:|---:|---:|---:|
| Existing S341 output, shadow | 6 | 3 | 0 | 2 |
| No S399 proposal, shadow | 54 | 11 | 12 | 7 |
| New S399 proposal, actionable | 4 | 0 | 0 | 0 |

No actionable veto. Three correct proposals and one half-tempo
proposal survived. The local rule explicitly accepts both octave
levels as support. A post-score check found a peak near twice the
proposal (1% tolerance) on the half-tempo case and none on the three
correct additions. This small, exposed comparison only motivates
checking doubled-rate evidence across archived proposals, including
correct slow tempos with strong subdivisions. Do not double automatically.

All nine qualifying slow intervals across seven songs contained a
flagged center. All seven had already abstained. Of 286 centers in
these intervals, 215 were flagged, 188 had a top-three peak matching
the local map within 1% and 142 had both. Centers overlap. Nine of
14 variable maps had a flag aligned with a change beyond 1%. On
steady maps four of 29 correct diagnostic clocks were flagged, all
outside the proposal route. Shadow clocks are S398 hypotheses and
do not grade the actual S341 output.

An independent decode and sliding power calculation confirmed the
deepest qualifying-length dip was 11.2 dB, below the frozen 12 dB
threshold. Leave this gate open. Use a separate
paired test with known attenuation and unchanged timing before any
claim about quiet transitions. No Rust change or hardware run.

## Reproduction

Use the S398 environment and private s402-20261214 directory with
the 80 numbered original packages starting at zero. The bindings file
contains their lowercase SHA-256 digests in order, LF separators and
no final newline. One worker, 3 GiB VM, 90 s child and 1800 s stage.
180 Python tests passed. Capture took 150.28 s (169360 KiB peak RSS).
Two scores matched byte for byte. Independent run grouping reproduced
every flag.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s402_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s402_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Bindings | 45244bc3daa382ea774aa0c936ba7aad7bddac8c74e52b08f4cc3701dfed0445 |
| Capture | 94cbcbd54460a073c0b6e2b7d2896e073478d2813df966f4f2883ab1739832f4 |
| Scores | 19779945e0a305c359346252ed5887436b811c2784b3bd0dd37e2e4a831f8468 |
