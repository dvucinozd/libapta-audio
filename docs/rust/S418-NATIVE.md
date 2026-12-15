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
