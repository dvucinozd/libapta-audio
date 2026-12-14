# S407 normalized power and quarter stability

Parent aaa9c3c. Host diagnostic on the same exposed 94 S406 inputs.
Test if a lower native peak is a safer tempo-only choice when stronger
across the whole song and every quarter. No training, tuning, reference
routing, grid changes, firmware or new acceptance claims.

Replay all S406 peaks and native outputs exactly. In the temporary
Rust harness compute 2*peak power/(bin count*energy) on the same
windowed third channel for each full scan and four S341 quarters.
For each candidate scan ±1% around its S406 refined millibpm in
each quarter. Keep the S341 interior-peak and 0.02 energy requirements,
40–300 BPM and four-quarter spread at most 1% of their mean. Record
all powers including boundary winners. Zero energy counts as zero.
Use the original S406 full rate for comparison and any shadow proposal.

Freeze the following rule before measurement. Only a stable, in-range
runner-up strictly strongest among all candidates in all five power
comparisons may replace a tempo-only output. Ties or incomplete support
keep S341. Keep grids unchanged and count hypothetical overrides there
separately. Also report full-power winner alone and reference-candidate
stability for attribution. Freeze decisions before reading references.
Reproduce S406 scores and use the same 1% tolerance, including when
more than one candidate could agree. Report both corroborated disputes
separately. Pass requires at least one corroborated correction, no lost
correct BPM, no other incorrect or unsupported changes and unchanged
grids. No retuning on these data. Independent transfer still required.

One worker, 3 GiB VM, 300 s build, 90 s per child, 1800 s per stage.
Retain failed artifacts and repair only integrity failures. No individual
scores or private inputs in Git. Extra scans bypass device work budgets.

## Result at 6a5a8586de47cbf32a373847d3c4e26a6820c6e6

Reject. Zero corrections on seven disputed tempo-only outputs, including
neither corroborated disagreement. Three of nine agreeing tempo-only
outputs would change incorrectly. The five additional shadow switches
on agreeing grid tempos were never routed. All eight switches favored
double the published BPM within 1%. No runtime or firmware change.

| Published BPM | Count | Reference available | Strongest full | Strongest all five | Stable reference | Shadow changes |
|---|---:|---:|---:|---:|---:|---:|
| Tempo only, agrees | 9 | 9 | 5 | 5 | 3 | 3 |
| Tempo only, disputed | 7 | 6 | 6 | 4 | 0 | 0 |
| With grid, agrees | 71 | 71 | 64 | 55 | 11 | 5 |
| With grid, disputed | 4 | 1 | 1 | 0 | 0 | 0 |

The other three outputs have variable maps and no proposed changes.
Both corroborated references won full power but neither won all five.
Among six available disputed tempo-only references every one fell below
the energy requirement in at least one quarter. Five had four interior
peaks with acceptable rate spread. One also had a boundary or missing
peak. Failure of the stability gate does not imply actual tempo drift.
Normalized power and steady subdivisions can favor a different beat level.

Retrospective ratio check only, comparing strongest full-song peak to
published tempo within 1%. All four competing full winners on agreeing
tempo-only outputs were doubles. Five of seven competing full winners
on disputed tempo-only outputs were at 3/2. This observation is exposed
and does not establish that multiplying by 3/2 would be correct. Keep
S341. Before any new selector, measure the prevalence and reliability
of these competing ratios on separate artists with stable reference
clocks and native tempo-only outputs. Include correct slow controls.
Insufficient independent cases should stop this line of work.

## Reproduction

Use the S406 environment and a private empty directory. After adding
the missing HZ import to the synthetic driver, silence and clicks
matched control bytes and the 120 BPM click winner led all five scans.
191 tests passed. All 94 S341 outputs and all S406 candidate traces
matched exactly. Independent checks of recorded rates and powers
reproduced 23 stable candidates out of 277. Build and capture took
191.60 s at 299648 KiB peak RSS. Scoring took 7.45 s at 100012 KiB.
Repeated scores were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s407_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s407_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 8a4c2eda717c4cc06585d7bffb4fa209764851b523053974eb92587104abbf58 |
| Scores | 1c27f9b6238829ef668dc8e6f7b53ced94e9199b7050353a3a48399f3bfbdc17 |
