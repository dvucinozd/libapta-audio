# S427 exclusive second scan audit

Parent 1c56cc9ccdb97074f4d0a101901eec7b866b31e5. Host only. Test
whether a second native lag search independently of the S425 vote
can corroborate the S398 local winner without supporting a rival.
Shared audio and prior exposure preclude independence claims.

Replay all 299 S425 records. Bypass 94 S341 outputs and 11 S422 gains
unchanged. Pair S421 scans on 47 remaining S356 songs. For all 147
external abstentions (S386, S402, S387, S390), recover missing scans
with the pinned S406 probe on hash-verified PCM. Require exact native
stdout, lag and first frequency against S422. S408 and DJ lack the
shared full S398 window inventory. No new sources, holdout or training.

Before opening clocks freeze S398 rank one as the local winner for
every remaining case, including S425 abstentions. Propose its BPM
only if native scan two is within 1% of it and the first two scans
match no other local candidate (local denominator). Require both
scans. Record first agreement separately, plus whether scan three
would expose a rival. No third-scan decision, retuning, grids or
meter. Count incremental frequency bins versus first, excluding
refinement and local feature costs. No embedded timing claim.

Replay S425 grades. Grade at 1% via S420. Separate correct first
confirmations, fixes, errors, unknowns, missed opportunities and
S425 subsets. Require a fix on S356 and outside, no wrong or unknown
proposal and no changed control. A pass permits more host work only.
One worker, 3 GiB VM, 90 s children and 1800 s per stage. Stop on
integrity failure. Preserve attempts, retry repairs only. Keep
individual records private.

## Result — reject for transfer

All 299 decisions paired. The 94 existing S341 outputs and 11 S422
gains stayed identical. The latter remain experimental. The 47 DAT
traces matched S421 and every one of the 147 external decodes matched
PCM, S341 stdout, lag and first scan. No change to device behavior.

| Set | Kept | Tested | Correct fixes | Half | Unknown | No proposal | No second | Rival veto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S356 | 72 | 47 | 11 | 0 | 0 | 36 | 10 | 1 |
| S386 | 12 | 32 | 4 | 1 | 1 | 26 | 0 | 1 |
| S402 | 9 | 69 | 4 | 6 | 1 | 58 | 6 | 6 |
| S387 | 7 | 25 | 2 | 0 | 0 | 23 | 1 | 1 |
| S390 | 5 | 21 | 4 | 3 | 0 | 14 | 1 | 0 |

Last two columns are subsets of no proposal. Every match corrected
a wrong initial estimate. All 14 good first estimates on S356 and
two outside stayed unpublished. No confirmations or harms. Local
rank one matched but was withheld on 24 DAT and 44 chart cases.
Of 33 S356 first misses, 22 remain unresolved. Third-scan rival
evidence occurred on 4/11 DAT fixes, 8/14 chart fixes and 4/10
half errors. A third-scan veto would discard more fixes than errors.

On the 13 S425 DAT fixes this rule retained ten. It skipped all
three wrong DAT votes and added one fix among earlier abstentions.
Outside S356 it retained eight of 29 fixes, corrected one old half
vote and added five fixes from abstentions. Six old half votes
remained half and four more appeared after earlier abstention.
One unknown came from each of the unknown and abstaining groups.

Exploratory breakdown after grading: all ten half-rate proposals
were at most 100 BPM with an S398 rival within 1% of double. Six
correct DAT and five correct chart proposals shared both properties.
Do not double or suppress by that pattern. Median / maximum absolute
error for matched local outputs was 0.01 / 0.34 BPM on DAT and
0.25 / 0.50 on charts. Labels are proxies. The second native rate
itself matched on 11 DAT but only 13 chart proposals.

### Cost and next decision

Frequency-bin counts include zero for a missing second scan.

| Cohort | First total / median / max | Second total / median / max |
|---|---|---|
| DAT | 4800 / 94 / 278 | 3391 / 73 / 237 |
| Charts | 13333 / 89 / 188 | 13711 / 93 / 201 |

The additional search totals 17102 bins versus 18133 first bins.
This only measures spectral search width. It excludes refinement,
local feature computation, memory and cancellation. The existing
host probe also scans rank three. No P4 time estimate or port.

Keep S341. Stop unconditional second-scan work. Next check whether
the 11 correct slow controls and ten half errors have distinguishable
evidence at the doubled rate using existing traces, including native
lag rank and frequency access. Separate DAT and charts and compare
with previous octave diagnostics before adding DSP. If the evidence
overlaps, retain ambiguity and close this route without tuning.

## Reproduction

Capture fbf1dcd9d2668eb448c2c9e6d88f9f9ad7b746b0 and scoring
dd38b6ffb37711278c1ea6d7c1a1d4ad2f8e3d6a. S426 WSL environment,
empty private directory. All 260 Python tests passed. Capture took
233.77 s at 191888 KiB peak RSS. First grade took 13.03 s at
111328 KiB. Both grades were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s427_capture.py" "$base" > log
for out in score check; do
    timeout 1800 python "$tools/apta_s427_score.py" "$base" "$(tail -1 log)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| S406 probe | 0d5696374b6bb7699ece1b5812b02db12f30f9fb6e5b9c3396dfae390ee0392f |
| Capture | 6504655f76767b39cde4946aae315e6efdbe621b6e8bb00f51a7dc936c652761 |
| Score | 76a65c0f66508e1c4ed567f92fbb957242e95738cf42d37726d7d4f9c8801a35 |
