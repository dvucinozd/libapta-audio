# S430 bar rotation and meter-free delivery audit

Parent bbd64043170fef73734cd796d143d7324bf63753. Use the exposed
S429 population and unchanged grades. For every passing grid with
meter (12 DJ, 17 S356) freeze timestamps for each of the four
possible first-beat ordinals. Score the full song and each time
quarter separately at inclusive 70 ms. Require a unique same winner
on all five comparisons with F1 >=0.80 whole and >=0.70 each quarter.
Check DJ winner against the direct anchor within 0.10 beat. Report
controls and disputes separately. Count controls broken by rotation.
Reference-assisted upper bounds only. No detector, automatic shift,
reserved data, training, relabeling, firmware or board operation.

In a temporary S341 host harness call the pinned legacy Delivery
constructor twice on each successful DJ result, removing only the
optional meter on the second call. Check identical BPM, count,
timestamps and per-beat tempo on both banks, geometry, absent meter,
unknown ordinal and beat-only lines using the extracted UI grid
method at 1 ms per pixel. Replay S429 unmodified stdout for all 59.
Audit engine and UI wiring separately. No physical display claim.
Freeze outputs before opening labels. One worker, 3 GiB VM, build
300 s, children 90 s, stages 1800 s. Preserve failures, stop on
integrity errors, retry repairs only. Keep individual traces private.

The initial grading attempt at 47b37b5 stopped before rotation
scoring. S429 tempo band keys are integers in memory and strings
in JSON. Only that section differed in memory. The serialized
report matched byte for byte. Compare the original serialized
form and rerun with the same frozen banks and scoring rules.
