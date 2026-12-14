# S408 competing ratios on separate artists

Parent a43feed. Host transfer diagnostic only. S407 suggested that
among native tempo-only outputs a stronger 3/2 alternative might
correct a disagreement and 2/1 might conflict with a correct slow
clock. Do not select or publish a new tempo. No tuning or training.

Take the complete unused suffix (indices 80–182) of the frozen S402
osu! catalogue, one recording per primary artist. S402 exclusions and
URL order apply. Check unique IDs and case-folded names across all
183, and PCM overlap against S403 and within this set. Aliases, guest
artists and alternate masters remain possible. Keep the S402 MP3
protocol. Account for other formats and ungradable maps without
replacement. Use pinned S341 control, S405 and S407 host probes. Require
byte parity on every delivery and exact first lag and frequency replay.
Freeze decisions before opening timing maps. Private files stay local.

Primary population is native tempo-only output on stable maps.
A competitor must strictly win full-song normalized power among
the S406 scans at rank two or three. Compare its refined millibpm
against displayed S341 centi-BPM at 3/2 and 2/1 with inclusive 1%
relative tolerance. Keep ties, first winners and other ratios separate.
Grade each actual alternative against the same chart as S341 at 1%.
Keep grids secondary. Do not pool discovery and transfer.

For a minimal development replication require at least four distinct
artists per ratio (the smaller S407 discovery count), including at
least two correct slow native controls at or below 100 BPM with 2/1.
These are screening minima, not statistical qualification. Require
every graded 3/2 competitor to correct a disagreement and every
graded 2/1 to oppose a correct native tempo. Any counterexample rejects
the pattern. Insufficient counts alone are inconclusive. In either
case stop this selector line and keep S341. No extension based on
observed outcomes. Report all counts and unknown support.

One worker, 3 GiB VM, 90 s child and 1800 s stage. Preserve failed
artifacts and retry integrity errors only. No firmware or board work.

## Result at eb0fcaad5adb99fd2d69dd898a5fe5bb75fe6252

Insufficient. Stop ratio-based selection. Both primary ratio counts
were zero, with zero qualifying slow controls. No counterexample was
possible in the empty cells. Do not interpret that as replication or
pool with S407. No changes to S341.

| Map support | Grid | Tempo only | No delivery |
|---|---:|---:|---:|
| Stable | 3 | 2 | 82 |
| Variable | 0 | 0 | 13 |
| Inadequate coverage | 0 | 0 | 2 |
| Outside range | 0 | 0 | 1 |

Two of three grid BPMs matched the map within 1%. Grid phase was not
scored. Neither tempo-only value matched. In one tempo-only case and
all three grids, the first scan won full power. The remaining competitor
matched the chart but fell outside both ratio bands. Charts are timing
proxies. These are development results on the catalogue suffix, not an
estimate of general library accuracy. All five deliveries matched both
probe outputs. All 103 inputs were MP3 pairs with distinct PCM hashes
outside the 299 S403 inputs. The 183 catalogue artist IDs and case-folded
primary names were unique. No new model or native algorithm.

Next audit the first native rejection stage for the 82 stable-map
abstentions using the frozen trace and retaining the remaining 16
abstentions separately. Compare the five delivered controls. No new
selector or threshold relaxation before identifying the dominant
failure mode. A stable chart alone cannot prove steady PCM.

## Reproduction

S407 WSL environment, original archived S405 and S407 executables.
Private s408-20261214 holds numbered packages starting at zero. Use
the URL-quoted catalogue suffix with safe characters `:/%?=&` and
one lowercase SHA-256 per package for bindings, both LF-separated
without a trailing newline. Capture took 168.18 s at 130192 KiB peak
RSS and scoring 2.00 s at 49432 KiB. 194 tests passed. Score replay
was byte-identical. An independent floating-point ratio check agreed.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s408_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s408_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Catalogue | 19ce69861c3b4b7408495b20e29a166f5210674153c3a8dc1b4629e74b574234 |
| URLs | bc15e0a1d728d7bc8d90a74a25b0a501bc45799b868f6c338192989788b7ae50 |
| Bindings | ac8f75596d0ffcfbfee4e2a79c0302cdae37cf0ed6836c2994c5e0c531c396d0 |
| Capture | f7c74e0b7e5a1cc2e8ae195ca4f44679884b4fd8fbadf6b0ed4714e9f1c252ca |
| Scores | 1f09d175290cff575ddd11b9d107d962cdb59fa6965590e828bd423370e3e590 |
