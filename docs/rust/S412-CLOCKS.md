# S412 corroboration of centered tempo additions

Parent 95829c4. Test whether both frozen S379 models support the
chart or the proposed tempo on the ten octave disagreements. Include
the 22 matches and two unsupported charts. Use all 34 S411 additions
in archive order, selected by delivery alone. Exposed development
audio, model training overlap unknown. No holdouts or training.

Use the S405 decoder and S366 CPU pipeline on hash-verified stereo
48 kHz PCM. Freeze events before loading chart scores. Replay S411
unchanged. Use S379 beat rates, four quarters with six or more beats
spanning at least half the quarter, all rates within 2% of their median.
Require both models within 1% of a clock to corroborate it. Report
both, either alone, neither/split and missing stability. On unsupported
charts test only the proposal and keep the chart unknown.

One worker, 3 GiB VM, 90 s decode, 1800 s per stage. Stop on any
identity, coverage, resource or replay failure. Preserve failed attempts,
retry only integrity repairs. No new selector, relabeling, tuning,
promotion, or change to S341. Keep individual evidence private.

### Recovery plan before scoring

The initial capture pace projects beyond the 1800 s limit. Keep that
limit and mark a timed-out attempt incomplete. Permit one separate
1800 s continuation for the missing suffix only, before any scoring.
Preserve the first attempt, pin the complete prefix by manifest, check
the installed weights, feature hashes, PCM order and event integrity,
and join in a new directory. No inference or selection changes. Stop
if incomplete or any check fails. Redirect stdin from /dev/null.

## Result — limited corroboration

All 34 unique PCM identities matched. S411 grades replayed exactly.
Two scoring passes produced identical bytes. Each model had enough
beats and span in every quarter. Independent slope checks using
covariance reproduced all stability decisions. Beat This passed the
2% spread test on 8/34 and madmom on 28/34. The eight stable pairs
were a subset of those 28. No inference about correctness follows
from one model alone.

| S411 group | Count | Both clocks | Chart only | Proposal only | No consensus | Unstable |
|---|---:|---:|---:|---:|---:|---:|
| Match | 22 | 6 | 0 | 0 | 1 | 15 |
| Half | 8 | 0 | 1 | 0 | 0 | 7 |
| Double | 2 | 0 | 0 | 0 | 0 | 2 |
| Unknown chart | 2 | — | — | 0 | 0 | 2 |

Only one of ten octave disagreements has dual evidence favoring the
chart. The other nine remain unresolved. Even 15 matching controls
lacked dual stability. Keep S411 rejected and S341 unchanged.
Next inspect local intervals on these frozen events to distinguish
sustained octave switches from isolated gaps or extra beats and
gradual drift. Include all controls, preserve the original S379 gate
and report unexplained cases. No new model run needed.

## Reproduction and limits

S405 WSL environment. Initial capture at
5382e0bf73635cafe36ed79948fa32851fbc57e0 reached timeout (exit 124)
after 22 complete entries, peak RSS 2395228 KiB. No partial scoring.
One continuation at af84da7402802693faac28bf4bceaf01ba999fc8
verified those entries and processed the remaining 12 in 824.14 s
at 2212608 KiB. Event decoding took 104.92 s at 2188640 KiB. First
scoring took 10.61 s at 106692 KiB. All 207 host tests passed.
This is a recovered host audit. No single-stage timing pass or P4 claim.

For a fresh run use an empty private folder and the S405 environment.
After a timeout preserve the incomplete folder. The resume command
below applies only to this exact prefix, from a new child folder.
Skip resume when the full features stage succeeds.

```sh
timeout 1800 python "$tools/apta_s412_models.py" "$base" features "$work" </dev/null
# Recorded recovery only, from continued/ with the original features in ../features
timeout 1800 python "$tools/apta_s412_models.py" "$base" resume "$work" ../features 22 4dbd706bc575038f316e860c19014b0f001ad7c77ea7837da2ed4d07eb1adfaf </dev/null
# From the folder containing all 34 entries
timeout 1800 python "$tools/apta_s412_models.py" "$base" events
LC_ALL=C sha256sum events/*.json > frozen.sha
timeout 1800 python "$tools/apta_s412_score.py" "$base" "$(sha256sum frozen.sha | cut -d' ' -f1)" score.json
```

| Private artifact | SHA-256 |
|---|---|
| Event manifest | f2119bd75400e925ee9e7a7b0ebfa15386b18649d0b399128472f4cb590fcc1f |
| Scores | 82e1b282eb25cc902c9362703a5e1e84325883554922d829bb7d65dc1e2a9124 |
