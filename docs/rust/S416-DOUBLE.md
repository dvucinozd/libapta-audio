# S416 doubling only on separate development audio

Parent 60369f662dc9b7ccd9f405c8dc5b4cb0082fc9ac. Hypothesis from
S415 direction split. A strict majority of joint double votes may
correct half rates without doubling correct slow music. Use all 58
S387 and S390 tracks in S403 order. Exposed development, distinct
PCM from S408. Artist, alternate encoding and training independence
unresolved. No holdouts or training.

Replay S341 then the S411 staged executable on abstentions, verifying
PCM and prior stdout. Primary set is every new S411 delivery up to
100 BPM. Separate challenge set is all 33 S403 diagnostic rates up
to 100 BPM including shadows, never replacing S341. Do not pool.
Capture S366 models once on the union in archive order. Bind PCM and
weights as S412. Use S415 unchanged. Only a strict joint majority for
double may change the diagnostic rate. Keep all other values including
half choices and abstentions. Freeze before S386 chart scoring at 1%.
Report each cohort, unchanged and unknown rates, fixes, losses, wrong
or unsupported changes and window coverage. Require both a correct
slow control and a half error per test set across cohorts, at least
one fix per set, no loss, wrong or unverified change. Empty classes
are inconclusive unless a veto already rejects. Reject on any veto
without tuning. Preserve S341, S411 and S403 outputs. No hardware.

Single CPU worker, 3 GiB VM, 90 s decode, 1800 s per stage including
each batch of at most eight model inputs. Preserve failed attempts,
stop on integrity failure, retry only operational repairs. Private
audio, events, identities and individual scores stay outside Git.

## Result — primary inconclusive, diagnostic challenge passed

All 58 PCM and S341 stdout checks passed. Twelve prior deliveries
bypassed S411. Of 46 retries, 15 delivered a tempo, seven at or below
100 BPM. Six of those seven also had an eligible S403 diagnostic rate.
The union contained 34 unique tracks with no exact PCM overlap with
S408. The two tests use different starting rates and must stay separate.

| Test | Tracks | Correct | Half | Other | Unknown | Double fixes | Original vote | No majority |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S411 on S387 | 3 | 3 | 0 | 0 | 0 | 0 | 1 | 2 |
| S411 on S390 | 4 | 3 | 0 | 0 | 1 | 0 | 3 | 1 |
| S403 on S387 | 17 | 11 | 5 | 0 | 1 | 1 | 7 | 9 |
| S403 on S390 | 16 | 10 | 3 | 1 | 2 | 1 | 7 | 8 |

No existing S411 tempo changed. The primary set lacks a confirmed
half error. All eight challenge half errors were unpublished shadow
rates. Two would be corrected and six had no majority. The other
25 challenge rates stayed unchanged, including 21 correct controls,
one unrelated error and three unknowns. No false doubling in either
test. The challenge result does not establish a fix for a delivery.

| Test | Windows | Original | Double | Half | Conflict | Outside | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| S411 | 173 | 98 | 4 | 0 | 18 | 47 | 6 |
| S403 | 562 | 247 | 54 | 0 | 43 | 190 | 28 |

Keep S341 unchanged and S411 rejected. Next screen the S402 development
archive for actual S411 slow deliveries on separate PCM. Check source
overlap and class coverage before spending more model time. If both
classes exist, use the same frozen rule on every eligible delivery.
Do not substitute shadow rates for a missing class or tune the majority.

## Reproduction

Replay e0d14f02b6a1e0971df6fc23fc66819659f5ffe6 and model capture,
votes and scoring 8085cae15c790df54604c0a465cb496bffddc30b. Use S412
WSL environment, empty private output directory and mounted scratch
directory. The frozen S411 executable and S403 capture are pinned in
the replay tool. All 221 tests passed. Two grading passes matched byte
for byte. Independent covariance fits confirmed every joint doubling
vote and track decision in both tests.

Replay took 97.93 s. Five feature batches took 374.35, 489.90, 512.80,
722.47 and 95.29 s. Peak reported RSS was 2660380 KiB. Event decoding
took 77.88 s, voting 1.77 s and first scoring 2.15 s. Host only.

```sh
timeout 1800 python "$tools/apta_s416_capture.py" "$base" "$work" </dev/null
for j in 0 8 16 24 32; do
    timeout 1800 python "$tools/apta_s416_models.py" features "$base" "$work" "$j" </dev/null
done
timeout 1800 python "$tools/apta_s416_models.py" events
LC_ALL=C sha256sum events/*.json > frozen.sha
events=$(sha256sum frozen.sha | cut -d' ' -f1)
votes=$(timeout 1800 python "$tools/apta_s416_models.py" votes "$events")
timeout 1800 python "$tools/apta_s416_score.py" "$base" "$events" "$votes" score.json
```

| Private artifact | SHA-256 |
|---|---|
| Replay | 3d3c7f3307b1d2199b3ccabc821c626f6fde20cd092b11fa9ecc5f94551402d8 |
| Event manifest | d2ef50d7ebfb0560b762470afe72e1ca3ba7ed739801c99088a6e9cf4bca4732 |
| Votes | 0b05bb86660e2daeab379cb8955a7962167c0ee855d159de33615698abdb3db2 |
| Scores | 7d46ea2dcc5357f795aa0d236581057823c24e8618654622d65b30c39fdcdb3a |
