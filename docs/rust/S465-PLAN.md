# S465 · Sample-rate decision trace

Host diagnostic only. Freeze S341 at 14c2acf137a8c709ce04889b00d5b105d0230afa.
Use all four already exposed S365 original MP3s (verify import manifest).
Decode each directly to stereo S16 at 44100 and 48000 with FFmpeg.
Also convert each decoded stream to the other rate. No labels or tuning.

Trace correlation lag, spectral peak, refined period, joint phase choices,
quarter support and final decision. Test whether the decision follows the
refined fundamental period by substituting the other direct rate's period
only in a diagnostic fold, leaving the original decision untouched.
If both cross-folds follow the donor, prioritize frequency estimation.
If both follow the receiver, prioritize input features. Otherwise report
interaction or inconclusive evidence. Require all 16 traces, unchanged
tempo and beat count vs uninstrumented replay, S464 direct control 04
and repeatable output. Report any control disagreements. No promotion.

Synthetic 120 BPM preflight before real audio. One worker, 3 GiB VM per
process, 1800 seconds per run. Private traces outside Git. Only technical
repairs after freeze. No board, new model, threshold changes or release.
