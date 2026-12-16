# S434 native click display and PLAY margin

One P4 boot on COM3. The opt-in wake experiment missed its timing
gate. Keep [S433](S433-COM3.md) as the comparison and S341 DSP
unchanged. No release or musical quality claim.

## Protocol

Same 17-load schedule, inputs and read probe as S433. One candidate,
no retraining or tuning. Seek a maximum clear time below 40 ms,
require improvement over 46794 us with stop, owner and screen each
below 50000 us. Require matching S433 music outputs, panel under
52 s on every full pass, no workload skips, watchdog or underruns.
After playback-only control, load the 3/4 click on passes 18 to 20
and imported 4/4 on 21. Even loads trigger PLAY. Require 1200 beats,
unknown phase and zero meter at 120 BPM with FNV 65464289 and
native panel under 60 s on pass 19. Require import precedence on 21.

## Observations

| Music | BPM | Beats | Panel seconds |
|---|---:|---:|---:|
| 01 | 136.98 | 1369 | 50.960259 |
| 02 | 123.10 | 0 | 51.795059, 52.065827 |
| 03 | 126.00 | 1260 | 51.061085 |

All fingerprints matched. All four passed 60 s. Three passed 52 s.
The verification command correctly exits 1 on the repeated 02 deadline.
The 13 music PLAY injections all passed 50 ms.

| PLAY duration in us | S433 median | S434 median | S433 max | S434 max |
|---|---:|---:|---:|---:|
| Work stop | 193 | 22459 | 6068 | 29897 |
| Owner | 21189 | 28237 | 37051 | 41026 |
| Panel | 37164 | 33527 | 46794 | 41435 |

Panel margin improved by 5359 us but missed the 40 ms stretch goal.
On pass 2 the transfer ended 6385 us after PLAY and the read returned
at 27720 us. Investigate task scheduling before adopting this change.
One boot per configuration cannot establish causation.

The read-only fixture probe discarded the loaded 3/4 analysis in RAM,
including 800 imported beats. The original file and export remained
untouched. Event 101 confirmed delivery at 33.035889 s and 108 marked
panel refresh at 33.092971 s. Native output matched the host fingerprint.
The 4/4 control retained its import (102). This tests the no-analysis
load path. A file with just the grid removed and other analysis retained
remains a separate case. No optical or listening verification.

The main capture included 177 mixer samples and 241996 ms of playback
control. USB skips and underruns remained zero until restoration.
No watchdog. During the stopped firmware write the last reported
skipped count was 2027. Ruzina s312 was confirmed in ota_0 with
COM3 keep, both media ready, controller present and both decks idle.

## Evidence

Companion source 65a4d1c47eb7b88d4d346699e3706e42eda1f39b.
Verifier cc44a378b56ee656ff74a2fcb9838da4323c076e.
S433 build plus --apta-wake --apta-click-probe, version s434-apta-wake.
Target Clippy clean, 234 host tests passed with one manual benchmark
ignored, 12 verifier tests passed. S433 report reproduced byte for byte.

| Artifact | SHA-256 |
|---|---|
| Application | d84999aefbf4449e84b5e0d96adc0236256c9f06e768c69b7e70408cc92a04a1 |
| Signed bundle | ed9ad536ff46e56886ef1a1cbf54723a4783170e1620f0e0ab1d5fcff277a212 |
| COM3 | 3304a08a1a9959fb7a25f7b6aa5a3179b79b94236e2a2b814a59ddf4a0eb5c56 |
