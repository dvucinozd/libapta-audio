# S360 tempo-only recovery on full songs

**Reject activation.** The opt-in host rule recovered two correct rates
and added one incorrect rate against frozen references. The default S341
path remains unchanged. This exercise cannot establish safe publication.

## Paired decisions

| Development group | Songs | Missing before | New BPM | Correct additions | Correct / emitted before | Correct / emitted after |
|---|---:|---:|---:|---:|---:|---:|
| [S356](PRODUCT-FULL-SONGS-20261213.md) | 119 | 58 | 2 | 1 | 58/61 | 59/63 |
| Separate spent DJ set | 59 | 5 | 1 | 1 | 54/54 | 55/55 |

All 115 existing full-song results were byte-identical by construction,
including all 102 grids. No new beats, meter or confidence. The adapter
also reproduced all 740 original short results, including the 253
passing grids. Those inputs were below the duration gate, so they test
preservation only. Results across both full cohorts and all 740 short
inputs matched the frozen harness. The separate group provided only five
recovery opportunities. It cannot certify a low error rate.

## Frozen rule

Source 24c2dc388a01062ec43304dfd08cf96828378e3d. Use original S341
traced WAV analysis. Only after a complete abstention due to a quarter
edge peak or inadequate local energy on 60 to 600 s PCM, independently
analyze three disjoint thirds. Require all of the following.

- Full-track harmonic estimate within 0.5% of the fundamental.
- At least two thirds deliver a tempo and at least one delivers a grid.
- Every delivered rate agrees with the fundamental within 0.5%.

Publish the rounded fundamental alone. Preserve the existing result
on insufficient evidence. Propagate analyzer errors. Veto any incorrect
or unsupported new rate, any change to an existing publication, or
zero correct gains in either full cohort. Score within 1% of reference.

Of 58 S356 abstentions, one failed the harmonic check, 48 lacked two
local deliveries and seven had a competing rate. Of the 24 known
cases with two correct full-track estimates, 18 lacked local support,
five had disagreement and one passed. On separate music two cases
lacked sufficient deliveries, one lacked a grid, one had disagreement
and one passed.

## Failure analysis

The incorrect addition was 4.7% above the reference. Both contributing
thirds emitted grids at the same rate and the third abstained. The
alternative centered estimator repeated the same full estimates.
Rekordbox modal tempo and tempo computed from the annotated first
and last beat agreed within 0.01 BPM.

After scoring, compare normalized Fourier amplitude of four-band
S346 onset flux at the two fixed rates, without a frequency sweep.
The disputed prediction had stronger periodicity in all three thirds
and full-track amplitude 0.0853 versus 0.0105 at reference. Periodicity
does not identify the intended pulse. Keep the error in the count.
Review it against independently annotated beats before using it as a
design example. Do not tune a threshold on the three additions.
Next examine the 18 cases lacking local deliveries despite correct
full rates. Measure support directly from local periodicity without
requiring each section to qualify for its own grid. Test against the
wrong-rate controls before changing any delivery.

## Scope and reproduction

S356 uses the original frozen 119 outputs and exact decoded PCM for
all 58 retries. Verify against Rekordbox modal BPM. The separate group
uses the [spent DJ development inventory](S6-RECORDED-DEVELOPMENT.md).
Verify all eligible source hashes and 48 kHz stereo geometry. Exclude
one of 60 songs longer than ten minutes. Reference tempo comes from
owner-verified frozen beat periods (2880000 divided by frames per beat).
No exact PCM duplicates with S356. Neither set is untouched acceptance
evidence. No training, reserved holdouts, firmware or P4 timing claim.

[Decision probe](../../tools/probes/bpm_recovery_probe.rs) and
[WAV adapter](../../tools/apta_bpm_recovery.py) are diagnostic only.
The adapter requires the existing traced S341 wav-audit control with
the exact rejection and tempo trace format. A normal release binary
does not provide this trace. The three extra analyses are host-only.

```sh
rustc --edition 2021 -D warnings --test tools/probes/bpm_recovery_probe.rs -o /tmp/s360-tests
/tmp/s360-tests
rustc --edition 2021 -O tools/probes/bpm_recovery_probe.rs -o /tmp/s360-probe
python -m unittest discover -s tools/tests -p test_apta_bpm_recovery.py
python tools/apta_bpm_recovery.py --probe /tmp/s360-probe --control "$CONTROL" "$WAV"
```

Local WSL rust-rewrite/s360-20261213 retains protocol.md, lock,
run.py, score360.py, parity.py, diag.py and frozen.sha. Use fresh
output copies. Constructor arguments are data root, S342, S356,
S350 and group clips, dj or main. Freeze all three before scoring.
Use S350 and S356 paths for score360.py. Rust tests, rustfmt,
Clippy, adapter tests, parity and all input checks passed. Sequential
3 GiB virtual limit, 90 s per analysis and 1800 s per group. Host
elapsed times were 1.30, 48.60 and 112.56 s, peak RSS 254612 KiB.

| Artifact | SHA-256 |
|---|---|
| Protocol | 8bd76afae8e9584be15fa7262ccde1a80cd481612d6c8574afe51fccba3eab82 |
| S341 control | 2e95918c1734555788e2ae87fd3d305b746ab77b242950c9ecefaf40417f7017 |
| Probe source | 711390fdec6abddf080d7596a072042d922b22e59e344279ffc0669ed062c374 |
| DJ inventory | 2fde991ddf548ee7864f3086a51c3dc9e1056366ffab23f21272193b3311818c |
| DJ labels | e7eac4ab8a80019b3da558c347d36242b827e485c7c66dff27c72fa8c25abbb8 |
| Frozen output manifest | 2ea176c2525aeb02be15cacdcf2bc3804ac7b811479b84d3a401007ae33a7b15 |
