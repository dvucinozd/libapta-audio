# S431 conservative native meter publication

Parent b1b81f164a1a2178b0e6edf1cad0fcbc39820cdf. Host-only Rust
candidate on already exposed development inputs. S341 stays fixed.
No training, fresh holdout, imported-grid edits, firmware or device.

For an existing meter split the original strength array by beat
index into four contiguous quarters using floor boundaries. Reapply
meter_phase for 3 and 4 to each slice with the original 0.09 score
and 0.045 margin. Count only the same winning numerator and original
ordinal after translating the slice origin. Require three or four
votes. Never add, rotate or change a meter. Otherwise publish
unknown beat phase and no meter. Preserve BPM and all beat times
and rates. No extra PCM, FFT or frequency search.

Replay every metered S429 output and every metered S350 clip on
the staged probe. Unmetered paths bypass unchanged. Include the
two full S341 synthetic 120 BPM controls (4/4 and 24-bit 3/4).
Freeze before scoring. Require byte parity on retention and exact
beat and tempo parity on suppression. Compare with keeping all
S341 meters and withholding all. Use S430 passing-grid controls
and disputes separately per set, failing grids separately. Use
locked S350 joint grades, reporting reference three separately.
Require both synthetic outputs intact and no lost joint success
anywhere. Require at least one aligned dispute suppressed on each
full-song set. Failure ends this candidate without tuning or port.
Passing only permits transfer testing. One worker, 3 GiB VM, 300 s
build, 90 s children and 1800 s stages. Preserve failures, stop on
integrity errors, retry repairs only. Keep source records private.
