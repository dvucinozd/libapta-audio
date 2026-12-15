# S417 S402 delivery screen and conditional doubling test

Parent bb91b951372440bba1e97b47b8244bd299c4a914. Use all 78 pinned
S402 MP3 inputs in archive order. Exposed development only. Check
unique PCM against S408 and S416 and source package hashes. S341
bypasses may already appear among prior controls. Alternate masters,
artist aliases and training overlap remain unresolved. No holdouts,
training, new publication or hardware.

Replay S416 primary selection exactly. Verify S341 bytes and PCM,
run S411 only after abstention, freeze all decisions before screening.
Only new positive S411 rates at most 100 BPM qualify. No shadows.
Screen eligibility with S386 charts at 1%. Require both a correct
control and a half-rate error. If either is absent stop inconclusive.
Otherwise retain every eligible track including unknowns. Keep labels
out of inference and use the unchanged S416 pipeline and vetoes.
Freeze events and votes before paired scoring. Require at least one
fix and no lost match, wrong or unverified change. No retuning.
Single CPU worker, 3 GiB VM, 90 s decode, 1800 s per stage including
each batch of up to eight inputs. Preserve failed attempts. Stop on
integrity failure and retry only repairs. Keep individual data private.

## Result — development screen passed

The 78 unique S402 package and PCM hashes were disjoint from S408
and S416. All PCM and S341 outputs matched the archive despite an
FFmpeg comment-frame warning during decoding. Nine prior results
bypassed the retry. Of 69 retries, 43 abstained, 17 exceeded 100 BPM
and nine qualified. Both screening passes found six half errors and
three chart matches. All nine entered the frozen model pipeline.

| S411 group | Tracks | Double | Original | No majority | Correct after |
|---|---:|---:|---:|---:|---:|
| Half | 6 | 4 | 1 | 1 | 4 |
| Correct slow | 3 | 0 | 2 | 1 | 3 |

Chart agreement rose from 3/9 to 7/9 in this selected subset only.
All four changes agreed within 1%. No wrong or unverified change.
One remaining error had a majority for the original half rate and
one lacked a majority. Do not relax the threshold to rescue either.

| Windows | Total | Double | Original | Half | Conflict | Outside | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Half | 115 | 58 | 22 | 0 | 2 | 30 | 3 |
| Correct slow | 70 | 0 | 41 | 0 | 15 | 12 | 2 |

The rule passed on actual host retry outputs. The small control set,
previous exposure, unknown model overlap and chart proxy limit the
claim. S411 remains rejected. S341, production defaults and firmware
are unchanged. No P4 feasibility or independent acceptance evidence.

Next audit whether existing bounded native features distinguish the
four supported corrections from slow controls in the same windows.
Include S416 controls and the S415 discovery set separately. Use the
model votes only for comparison after freezing native measurements.
Do not treat mere doubled-peak presence as sufficient (S403).

## Reproduction

Screen 9b7d2714d0507fb83dc353e18991308627689846 and conditional
test e6f9da2991673960eece985c4641523e016d229c. S416 WSL environment,
empty private directory and mounted scratch. All 224 tests passed.
S416 votes replayed exactly. Two S417 score files matched byte for
byte. Independent covariance fits confirmed all 185 doubling votes
and nine change decisions.

Replay took 139.28 s. Feature batches took 567.84 and 50.76 s,
event decoding 24.28 s, voting 1.84 s and first scoring 3.17 s.
Peak reported RSS was 2581724 KiB on the host.

```sh
timeout 1800 python "$tools/apta_s417_capture.py" "$base" "$work" </dev/null > replay.log
timeout 1800 python "$tools/apta_s417_screen.py" "$base" "$(tail -1 replay.log)" > screen1
# Continue only with the pinned eligible screen.
for j in 0 8; do
    timeout 1800 python "$tools/apta_s417_models.py" features "$base" "$work" "$j" </dev/null
done
timeout 1800 python "$tools/apta_s417_models.py" events
LC_ALL=C sha256sum events/*.json > frozen.sha
events=$(sha256sum frozen.sha | cut -d' ' -f1)
votes=$(timeout 1800 python "$tools/apta_s417_models.py" votes "$events")
timeout 1800 python "$tools/apta_s417_score.py" "$base" "$events" "$votes" score.json
```

| Private artifact | SHA-256 |
|---|---|
| Replay | 0c17e8f10fb7fa49c7b050be4d5c24ad67efb00ec2926837de13b6f6407a5d6a |
| Screen | aa29fb3463a3101f4bd32078c1e8303603a894d6e2f99f7dc012e7486e5d3c40 |
| Event manifest | e40d66e556cab5e3076db7fecfb18bc56d9b5fd85752cce043208433bfbecab6 |
| Votes | ba32420910f701241933e57a3183737d706a1dfb3dc1a9edc63fb1754c8d7bc5 |
| Scores | cfa87e76ff4327dd339292fa373992a0a67182edba68a04b6e3ab98686b00af1 |
