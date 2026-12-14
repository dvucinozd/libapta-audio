# S403 doubled-clock support

Parent 4b83bff. Host-only diagnostic on exposed archives. No training,
threshold search, reference routing, new publication or hardware. S341
and all prior grades stay fixed. S402 suggested that doubled support
might identify a half-tempo proposal. Test the literal observation
before designing another selector.

Freeze S399 proposals after S341 bypass. Count any S401 top-three
peak within 1% of twice the proposal over complete 12 s windows at
one-second hops. Report support fraction including empty windows.
Do not interpret absence above the 300 BPM search ceiling as evidence
against doubling. Separate proposals, prior and abstaining shadows.
Shadow rate is S398 rank one. Never double automatically.

Replay every S399 proposal from S386 and S356 using S401 archived
peaks and all S402 tracks separately as discovery. Add all 32 S387
and 26 S390 paired slow/fast originals using S402 processing and
require identical decoded PCM and S341 output. Also measure the same
predicate separately on S380 top-three peaks (different weighting,
three-second hop) across all five sets, including the remaining S398
shadows. Never pool the two feature definitions.

After freezing, grade S356 using S398 DAT and other sets using S386
chart rules. Variable maps stay unknown. Report false flags on correct
rates including slow controls at or below 100 BPM, and misses on half
tempo. Reject on any false flag or missed half, including shadows.
Empty classes are inconclusive. Keep S402 separate from evidence
of transfer. Preserve individual outputs locally. One worker, 3 GiB VM,
90 s child and 1800 s stage. Stop on integrity failure, preserve failed
artifacts and repair only the fault.

## Result at 7e2800b17f37841cd4685dfbe5265805f33cdad7

Reject. Counting a doubled peak flags every correct slow diagnostic
clock as well as every half-tempo error. This mixes subdivisions with
true tempo. Faster clocks have less opportunity for a doubled peak
on the fixed lattice. Even on S402 all seven correct shadow or proposal
clocks up to 100 BPM were flagged. The initial comparison of four
proposals hid this effect.

| S401 local peaks | Songs | Correct flagged | Correct slow flagged | Half flagged | Correct proposals flagged |
|---|---:|---:|---:|---:|---:|
| S386 subset | 7 | 2/3 | — | — | 2/3 |
| S356 subset | 7 | 7/7 | 1/1 | — | 7/7 |
| S387 | 32 | 11/18 | 11/11 | 5/5 | 0/2 |
| S390 | 26 | 10/14 | 10/10 | 3/3 | 1/2 |
| S402 discovery | 78 | 7/29 | 7/7 | 26/26 | 0/3 |

Across 19 proposals both methods flag the same ten of 17 correct,
one unsupported and one half. Only discovery has an actionable half.
Outside discovery the slow local support fractions overlap (correct
23.9–100%, median 65.5%, half 12.5–97.2%, median 42.0%). No monotone
threshold can separate them. S380 independently computed on all 299
flags 44/44 correct slow and 52/52 half clocks. Outside discovery
its slow medians are 86.9% and 86.0% respectively. These include
shadows and do not grade or alter existing S341 deliveries.

182 tests passed. Capture 99.50 s, 186292 KiB peak RSS, 58 fresh
probe outputs identical to S341. Independent interval arithmetic
reproduced all peak counts. Scoring twice produced identical bytes.
Use S402 environment in a private empty directory.

```sh
timeout 1800 python "$tools/apta_s403_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s403_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | f4106f88ba724b010a71b6fbaea20d070e36cda6da4881b9e76866b3e8622f27 |
| Scores | 1e9df48b4d5b266c7ddaa9f9b2977426e4fceb722a464f8b240e4441a45fcfe8 |
