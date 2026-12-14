# S397 full-song band safety check

Supplement S396 with all 119 previously studied S356 songs. Registered
before inspecting S396 outcomes because only three stable S386
abstentions were below 160 BPM in the earlier report. Separate datasets
and references. No new tuning, training, native or holdout changes.

Keep 61 frozen S341 outputs byte-identical by bypass. For all 58
abstentions run unchanged S387 and S390 linear diagnostics on S341
verified full PCM only. Freeze capture before DAT analysis. Use S375
reference verification, modal DAT centi-BPM and S381 grade at 1%.
Split rates per S396. Report both proposals on missing tracks,
including half and double errors relative to modal BPM. Reject any
wrong or unsupported addition. No fresh acceptance claims. One worker,
3 GiB VM, 90 s child and 1800 s stage timeout. Preserve integrity
failures, repair before retry. All per-track data stay local.

## Result — reject both

All 61 prior deliveries were preserved by bypass. All 58 missing
tracks had supported DAT references. No edge cases.

| Missing subset | Rule | Correct | Half | Double | Other error | Absent |
|---|---|---:|---:|---:|---:|---:|
| Outside (42) | S387 | 0 | 0 | 0 | 22 | 20 |
| Outside (42) | S390 | 0 | 0 | 0 | 19 | 23 |
| Inside (16) | S387 | 3 | 1 | 2 | 0 | 10 |
| Inside (16) | S390 | 3 | 1 | 1 | 0 | 11 |

Overall S387 would add 3 correct and 25 wrong. S390 would add 3 correct
and 21 wrong. The reference split is unavailable during inference.
Exploratory S396 ratio check on outside errors found one 2/3 and four
4/3 rates for S387, zero and two for S390. Seventeen outside errors
per rule matched neither ratio. A targeted triplet veto cannot address
most errors here. Keep S341. Test broad-range candidate coverage and
whether independent evidence exists for entering the narrow search.

## Reproduction

At 900697c8ea165f3a0367a4b6129b1760b187c931 all 167 tests passed.
Capture 189.92 s (438212 KiB peak RSS), scoring 3.05 s (50512 KiB).
Repeat grading was byte-identical. Use a separate empty directory
with the S396 environment and existing verified S356 files.

```sh
timeout 1800 python "$tools/apta_s397_capture.py" "$base" capture.json > log
timeout 1800 python "$tools/apta_s397_score.py" "$base" capture.json "$(tail -1 log)" scores.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 6b0bdeafb3492fe7e61dc990762f47137096bc0003ad221838d7029c770cf5df |
| Scores | affa1ee4a9517fb6d7ffa5989f10df8e500216f6dcc746b863dc54759a226d68 |
