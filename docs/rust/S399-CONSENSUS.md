# S399 quarter consensus among three candidates

Parent 599f35a. Use only frozen S398 numeric windows and rates for the
selector. Test if peak rank evidence without path votes can safely
choose among the three, including runners-up. Bypass S341 deliveries
unchanged. Divide windows chronologically into four near-equal groups
(earlier groups take remainder). Within each quarter give each candidate
3/2/1 for its best peak within 1% in each window. Require the same
unique winner in all four, first peak in at least two thirds of each
quarter and score at least 1.5 times the best rival in each quarter.
Count empty windows against support. Otherwise abstain. No reference,
artist, band, dataset or identity routing.

Freeze before replaying S398 grades. Require at least one correct
addition on each dataset, zero wrong or unknown additions, no prior
delivery changes. Retain all abstentions and unsupported denominators.
Reject on any failure without tuning. Development only, no training
or activation. Same private data and limits as S398.

## Result — reject at b57ef479010fb55c44130ac1998aad9955d676a7

| Set | Prior kept | Correct additions | Wrong | Unknown added | Still missing |
|---|---:|---:|---:|---:|---:|
| S386 | 12 | 3 | 0 | 1 | 28 |
| S356 | 61 | 7 | 0 | 0 | 51 |

Every selection was the first candidate. No lower-ranked alternative
was recovered. S356 passed this development screen. S386 failed the
unsupported-publication veto. The ten correct additions are relative
to S341. An exploratory comparison with S381 found three overlapping
correct additions and seven unique to S399. S399 lost one correct S381
addition. Both selected the same variable chart. That chart contains
eight independent timing points, with max/min tempo ratio 1.31206.
This span does not establish how much audio follows either rate.
Keep the original unknown grade. Inspect change timing and the raw
window evidence before adopting another constant-rate decision.

## Reproduction

Use the S398 environment and private empty working directory. All 172
tests passed. The S398 score replay matched. Decisions and scores each
repeated byte-identically. Selection 1.98 s (43696 KiB peak RSS),
scoring 3.94 s (62560 KiB). No firmware or hardware testing.

```sh
timeout 1800 python "$tools/apta_s399_consensus.py" "$base/s398-20261214" capture.json > log
timeout 1800 python "$tools/apta_s399_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | c43e32e027dee0d6947c3610a3995a3a7502d232575cdaa314bde607ae51e683 |
| Scores | 8eb893f213124dc33859135a2c49e8582e7bb5d4fc077bbb43e67174dd1a0a06 |
