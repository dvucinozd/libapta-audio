# S401 unsmoothed local tempo evidence

Parent e49b831. Host-only diagnostic on exposed data. Select the 14
S400 rows with a timing audit by sorted unique PCM hash. No status,
reference or timing enters the detector. Replay S398 probe bytes and
S399 decisions. Only a veto is allowed on the eleven new proposals.
Shadow flags on three abstentions use the first S398 candidate. Leave
other abstentions and all S341 outputs unchanged.

Test whether the smoothed path hides sustained loss of the proposed
clock. Use S380 Rust envelopes, normalization and peak spacing. For
all window lengths keep only lags 1 and 2 (relative weights 40 and 25,
renormalized) so 40 BPM still leaves one second overlap in four seconds.
Use S374 40–300 BPM lattice, prior and S380 raw peak floor 0.10. One
second hop, full windows only, no path. Primary length 6 s. Compare
4 and 12 s as diagnostics only. A window is contrary when it has peaks
but none of its three peaks supports the proposal, half or double
within 3%. Empty windows break runs. Require five consecutive contrary
centers anywhere. This is loss of support, not a decoded new tempo.

Freeze outputs before scoring. For timing only, compare each explicit
chart rate against the rate with longest cumulative duration (earlier
wins ties). Identify changed spans beyond 1% and test whether a flagged
run includes a center there. Separately report top-three matches to the
instantaneous chart rate at 1%. Primary screen requires vetoing the
unknown S399 addition with overlapping evidence while preserving all ten
correct additions. Report all four maps, unsupported times and false
flags separately. Reject on regression without tuning. No training,
hardware, relabeling or fresh acceptance claim. Keep raw data private.
One worker, 3 GiB VM, 90 s child and 1800 s stage. Preserve failed
artifacts and retry integrity errors only.

Private cohort SHA-256
`804d44cabcf971b0bbdd2fb537b99bfa50a6545a1ef1105c3277bce1fa719a6d`.
