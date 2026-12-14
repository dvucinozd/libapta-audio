# S393 APTA speed stability audit

Parent bdd86da. Host replay only, all 20 S392 renders, four known
recordings at five speeds. Do the frozen S387 and S390 proposals change
level with speed as Rekordbox sometimes does? Preserve S341 control
bytes and all prior grades. No learning, parameter changes, new audio,
device run or qualification. Original selection favored half-rate cases.

Capture using WAVs only, a constant temporary path for S341 and PCM for
S387/S390. Freeze output before opening the S392 manifest and scores.
Require every geometry and PCM hash and exact S387 diagnostic replay.
Use S392 actual scaled centi-BPM and 1% tolerance at full and half.
Report control, proposals alone and bypass (keep S341 whenever present).
Separate missing, neither, octave changes and coverage changes. Compare
179 vs 181 within each recording and all five speeds for consistency.
Stable level requires five observed estimates of the same supported
level. A missing estimate is not an octave flip. Report Rekordbox level
agreement among supported pairs only. No detector selection from this
audit. One worker, 3 GiB VM, 90 s child and 1800 s stage limits.
Stop on integrity failure, repair and repeat without overwriting runs.
