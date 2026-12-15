# S418 bounded Rust local power comparison

Parent 8b04cdb. Diagnostic on exposed material. Can both S341
novelty channels independently prefer the doubled clock in the four
S417 fixes without doubling slow controls? Use all nine S417 inputs,
both S416 sets separately (7 and 33, overlap allowed), and all 34
S415 discovery inputs. No models during capture, tuning, holdout,
training, deployment or new product output.

Use the S405 private Rust build on verified identical PCM. Require
S341 stdout parity. In the normalized native bins before lag scoring,
reuse the third channel as scratch and restore the sum. Use exact
S415 nonoverlapping time windows, hop index times in [start,end).
Per channel subtract the local mean, apply the native periodic Hann
and evaluate the native Goertzel power at the nearest quarter-bin
for B and 2B. Require strictly higher power at 2B and the existing
quarter energy floor (2% normalized power) in each channel. Above
300 BPM doubled target withhold the vote. Strict majority of all
windows to flag. Constant extra DSP state, four power calls per window.
No doubled-peak presence shortcut. No frequency search or threshold fit.

Freeze measurements before opening S415–S417 votes or grades.
Compare per window and song against frozen host double choices and
score changes with original charts at 1%. Require all four S417 fixes,
no lost chart matches or wrong or unsupported changes in any set.
Reject on any veto. Preserve prior grades. No pooling, no tuning.
One CPU worker, 3 GiB VM, 300 s build, 90 s children and 1800 s per
stage. Stop on integrity failure, preserve failures and retry repairs
only. Private traces and media stay outside Git.

## Result — reject

The bounded rule missed all four S417 corrections and doubled one
correct slow rate. No native flag matched a model doubling decision
at track level in any set. Keep S341 and all original scores. The
S417 host result does not transfer to this two-band power rule.

| Set | Tracks | Chart matches before | Model doubles | Rust doubles | Fixes | Lost matches |
|---|---:|---:|---:|---:|---:|---:|
| S417 primary | 9 | 3 | 4 | 1 | 0 | 1 |
| S416 primary | 7 | 6 | 0 | 0 | 0 | 0 |
| S416 challenge | 33 | 21 | 2 | 5 | 0 | 5 |
| S415 discovery | 34 | 22 | 4 | 1 | 0 | 1 |

| Set | Windows | Model double | Rust double | Both |
|---|---:|---:|---:|---:|
| S417 primary | 185 | 58 | 50 | 1 |
| S416 primary | 173 | 4 | 16 | 0 |
| S416 challenge | 562 | 54 | 93 | 0 |
| S415 discovery | 661 | 103 | 64 | 12 |

S416 sets overlap on six tracks. Model double means the frozen joint
vote at window level and its strict majority at track level. Comparisons
use only that direction even on S415. No unknown rate was changed.

An independent check on S417 used S380 raw bands, local centering,
a periodic Hann and a double-precision FFT padded to four times the
window length. All 185 decisions matched. Among 58 joint double
windows, the doubled component cleared the energy floor in 14 bass
and six upper windows, only four in both. Only one also beat the
original component in both bands. By contrast, on the 70 correct
slow windows, doubled power exceeded original power in 61 bass and
53 upper windows. Strong subdivisions can be present at the correct
slow rate. Do not tune the floor or promote a reversed rule.

Next audit the original and doubled clocks against actual local onset
timing in the S380 envelopes. Compare separately the positions on the
slow pulse and halfway between pulses for each band, including relative
timing offsets. First check whether that evidence distinguishes the
four corrections from the slow controls before proposing a new rule.
Preserve the negative results of earlier subdivision tests.

## Reproduction

Host source 4b0b0bcde2b411660c6ea10b1ffa62ce929ac6d8. S417 WSL
environment and empty private directory. Rustfmt and 226 tests passed.
The synthetic 120 BPM click flagged 60 BPM and retained 120 BPM.
All 77 unique PCM inputs matched their archived hashes. All 83
measurements reproduced S341 stdout exactly. Two scoring runs were
byte-identical. Build and capture took 148.89 s at 296672 KiB peak
RSS. First scoring took 3.26 s at 86716 KiB. No target timing,
memory, cancellation or firmware evidence. The private probe receives
the archived starting tempo externally, so scheduling the new work
after a native decision remains outside the experiment.

```sh
rustfmt --edition 2021 --check "$tools/apta_s418_probe.rs"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s418_capture.py" "$base" "$work" </dev/null > log
for out in score check; do
    timeout 1800 python "$tools/apta_s418_score.py" "$base" "$(tail -1 log)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Rust probe | c35dda933971ff991ad07b6cd8b8345137ee9e6019d3b9bb5f4ff3090df8db75 |
| Capture | 2f8a08dee2a12e8ef20d115451188c1dc96ed63156e0033b21899a9e6a5a8342 |
| Scores | b342b0062834264b6303bee5abf9183b3fbe8ea247284c1b83e53a743d76a60a |
