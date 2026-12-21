# Native Rust migration

## Native JC1060 migration, N00 (2026-12-22)

Use the [N00 plan](https://github.com/dvucinozd/ruzina-apta/blob/f0bfe9a054ec677e998e1740edb3f79243164fda/docs/native-p4/README.md)
and [live checklist](https://github.com/dvucinozd/ruzina-apta/blob/codex/p4-v3-native-rust/docs/native-p4/progress.md)
on ruzina-apta branch codex/p4-v3-native-rust. Start with H01a shared HS
hub policy on host. N01a is read-only identification when the new unit
arrives. No physical native qualification yet. Minimum revision 302.
Keep the DSP pin 207cf0d. S495 remains independent host profiling work.

The s316 return policy below is specific to the original rev103 unit.
Identify it by device, never by COM number alone. Its s316 app header
allows 100-199 only. Preserve the new unit's own factory image and use
a separate verified recovery path. Never cross-flash.

## APTA analysis history and controls

**S463 onward, 2026-12-22.** [S463](S463-ADVANCE.md) improved beat advance
on 34 variable-tempo recordings. Retain the diagnostic for future work.
[S464 native MP3 reader](https://github.com/dvucinozd/ruzina-apta/blob/c42856e2b0080f5787cafbf20d48d2674d135bf2/docs/reviews/2026-12-20-apta-mp3.md)
matched playback PCM through the WAV path on eight host inputs. S459 stays open.
[S465](S465-RATE.md) traced S365 04 to an interaction between the
refined period and the discrete phase maximum.
[S466](S466-RECOVERY.md) rejected interpolation after no target recovery
and one additional wrong DJ grid.
[S467 MP3 owner](https://github.com/dvucinozd/ruzina-apta/blob/72b11e05704e005ca9700f74b724909924b87ef9/docs/reviews/2026-12-20-apta-mp3-owner.md)
connects the opt-in stopped-deck reader. Six real MP3s matched playback
PCM on the host. RISC-V Rust library built. MP3 prefix preview remains open.
[S468 MP3 on COM3](https://github.com/dvucinozd/ruzina-apta/blob/481e3863ccf5c4e9907069ee87f2186f98f63ab3/docs/reviews/2026-12-20-apta-mp3-com3.md)
matched 01's host hashes at 45.479 s while deck 2 played on the same
stick. The grid was 94 ms early in the median against the MP3 DAT
(see [S365](S365-PAIRS.md)). Tracks 02 and 03 failed at 60 s without
native results. The imported control was preserved. PLAY released
the job within 6.525 ms in two trials. Both trials returned to s315.

[S469 MP3 profile](https://github.com/dvucinozd/ruzina-apta/blob/5086b2a0b7bb2ffae0b494d95d5642b63bf788b7/docs/reviews/2026-12-20-apta-mp3-profile.md)
confirmed inner deadline expiry on 02 (idle and playing) and 03
(playing). Producer service took 26.82–29.49 s on the playing misses.
PLAY during a live index read released the job in 3.622 ms. The host
preserved all seek anchors and durations across 512/2048/4096 byte
windows on four files. The board returned to s315.

[S470 MP3 seek index](https://github.com/dvucinozd/ruzina-apta/blob/9445cd9d287ef8c2025bd85418bd08de1bded773/docs/reviews/2026-12-21-apta-mp3-index.md)
met 60 s for 01–03 with deck 2 idle on two boots. With playback, 01
finished in 38.14–39.56 s and 02/03 still expired. All seven PLAY
releases met 50 ms. Five packet errors before playback on boot one
were absent on boot two. Both runs restored s315.

[S471](https://github.com/dvucinozd/ruzina-apta/blob/631461222a20118ce87a9d209c4e462ccf434deb/docs/reviews/2026-12-21-apta-mp3-throughput.md) compared 8 and 16 advances on two boots.
The 600 s MP3 reached 277/316 s idle and 152/184 s playing at expiry.
Completed results matched S470. 28 PLAY releases passed, worst 42.458 ms.
Startup packet counts were 4 and 1, flat during analysis. Both runs
restored s316. Keep 8 as control and stop increasing the count.

[S472](https://github.com/dvucinozd/ruzina-apta/blob/47c1097d8115d34636c3aba0490cda875daa76ce/docs/reviews/2026-12-21-apta-sequential.md) removed native MP3 seek snapshots.
Five files matched playback PCM byte for byte. Free PSRAM at low water
rose 109,700 bytes. Against S471 at eight advances, 05 reached 286.77 s
idle and 153.87 s playing at expiry. PLAY 14/14 within 7.285 ms.
Restored and verified s316.

[S473](https://github.com/dvucinozd/ruzina-apta/blob/af00a081b9befa847d04929cf5e91f6fbec8eaa4/docs/reviews/2026-12-21-apta-codec.md) isolated MP3 timing without DSP.
Discard the duplicate-codec image. On corrected S473b, 05 with playback
reached 10.83x inside codec calls, 9.43x inside decoder steps and 3.16x
overall. Only 189.55 s of 600 s decoded. Both boots restored s316.

[S474](https://github.com/dvucinozd/ruzina-apta/blob/fc85c3e60d79fb5b39f390cdd4e8ebde60374c95/docs/reviews/2026-12-21-apta-index-reuse.md) reused tagged MP3 reads under an opt-in flag.
S474b reached 399.02 s idle and 232.78 s playing on the 600 s control
before expiry. Full seek coverage arrived later and 03 was slower.
Completed results matched S472. Both boots restored signed s316.

[S475](https://github.com/dvucinozd/ruzina-apta/blob/e8aaac5da3f498c35fc01a287ae231ecd9e3945e/docs/reviews/2026-12-21-apta-partial-seek.md) reproduced exact PCM in all 54 host seeks. Partial CBR indexes
forced linear decoding even inside coverage. On 05 at 598 s, logical
reads rose from 15 to 46,641. PLAY cancellation and reload checks passed
on host. No P4 trial. Live s316 remained in ota_0.

[S476](https://github.com/dvucinozd/ruzina-apta/blob/626d8bf7ffc6a52ff41593198e9f6e72b9a25aa4/docs/reviews/2026-12-21-apta-prefix-seek.md) matched all 54 host seeks with an opt-in Info prefix and
interruptible index extension. The 598 s jump on playing 05 fell from
1042.445 to 2.013 ms in memory but still requests about 14.34 MB.
Live s316 was verified unchanged. No board trial.

[S477](https://github.com/dvucinozd/ruzina-apta/blob/7c297cdc63778c7e7fb1726a77380104aca6986d/docs/reviews/2026-12-21-apta-p4-seek.md) measured 18.749 and 45.481 s on P4 for uncovered 02/05
jumps with playback. A new load waited for the old seek. PLAY drained
analysis within 6.935 ms. One pre-load packet error, none added during
measurement. Both boots restored signed s316 ota_0. Keep reuse and
prefix seeking opt-in. The 60 s MP3 analysis deadline remains open.

[S478](https://github.com/dvucinozd/ruzina-apta/blob/77aad9c05040c47588b66fc073ba938b7c775406/docs/reviews/2026-12-21-apta-owner-preemption.md) cancelled both seeks before replacement on P4. Pausing
native work during demand reads reduced 02/05 jumps to 3.905/11.160 s.
PLAY drained within 0.835 ms without observed read overlap. Four pre-load
packet errors, none added during measurement. Signed s316 restored.

[S479](https://github.com/dvucinozd/ruzina-apta/blob/1bc650ba2e4eb212c0620fc0d4793f32499d6a38/docs/reviews/2026-12-21-apta-demand-ranges.md) matched 216 host seeks. On P4, 32 KiB demand reads reduced
02/05 jumps to 2.924/8.605 s. Both replacements passed. PLAY drained
within 15.205 ms including a separate 4.374 ms read overlap. Five
pre-load packet errors, none added during measurement. Restored s316.

[S480](https://github.com/dvucinozd/ruzina-apta/blob/bd19085d7bc2b251b14c75bb4d1f32f963c7dc6e/docs/reviews/2026-12-21-apta-seek-cost.md) measured 2.821/8.520 s for distant 02/05 seeks.
Gaps between ranges accounted for 42.66/44.49%, physical driver service
24.56/24.18% and index work about 1%. Both replacements passed. PLAY
drained within 3.079 ms with read overlap on 05. One pre-load packet
error, none added during measurement. Signed s316 restored.

[S481](https://github.com/dvucinozd/ruzina-apta/blob/f05859edd443bca6f5fb36dd3b650186c9cfb7f7/docs/reviews/2026-12-21-apta-turn-gaps.md) measured
2.922/8.707 s to first block for the distant 02/05 jumps. Audio window
waits took 51–53% of gaps and peer polls outside waits took 38–41%.
All six positions and both replacements passed. PLAY drained within
5.583 ms. Five packet errors before first load, none added under test.
Signed Ruzina s316 restored and verified on COM3 and Web Remote.

[S482](https://github.com/dvucinozd/ruzina-apta/blob/42ab00385a2b1ce827bae39ab93d193d800d7ec5/docs/reviews/2026-12-21-apta-post-read.md) moved the
same guard after demand reads. Across two passes on one boot, 02 took
2.759–2.832 s and 05 took 8.016–8.058 s to first block. Both beat S481.
All ten positions and both replacements passed. Seven PLAY drains within
15.015 ms, zero audio errors during measurement. Signed s316 restored.

[S483](https://github.com/dvucinozd/ruzina-apta/blob/df956f893433676ff76ed332cc37bca2c48b1c3b/docs/reviews/2026-12-21-apta-analysis-budget.md) reused the
S482 image. At 60 s, 05 reached 406.00 s idle and 223.37 s playing.
Decoder plus ingestion alone achieved 8.13x and 6.16x. 02/03 expired
with playback. All five host PCM checks and 14 PLAY trials passed,
worst 13.981 ms. One startup detach recovered before loads. No new
audio faults during measurement. Signed s316 restored and verified.

[S484](https://github.com/dvucinozd/ruzina-apta/blob/7bbc098caed7a6117ef21776e30df090f6fcd1b9/docs/reviews/2026-12-21-apta-direct-pcm.md) isolated MP3 PCM consumption
and removed S16 repacking with libapta 207cf0d. All five exports and a
mono MP3 matched playback PCM and WAV analysis. Synthetic stereo feed
time fell 48.57–50.63% on host. RISC-V Rust library built. No device
trial. Ruzina s316 verified unchanged.

[S485](https://github.com/dvucinozd/ruzina-apta/blob/6c64228a0cfd0c83e08eb46f35475cdcb50f1feb/docs/reviews/2026-12-21-apta-p4-direct.md) confirmed direct PCM on P4.
Ingestion time per frame fell 37.93–40.34%. Playing 02/03 finished in
57.306/59.128 s with matching outputs. At expiry 05 reached 474.18 s
idle and 246.13 s playing. All 14 early PLAY drains passed within
7.205 ms. One recovered startup detach, no new audio faults during
measurement. Signed s316 restored and verified.

[S486](https://github.com/dvucinozd/ruzina-apta/blob/e5c39224740725506d9e4b301e5047e33002607c/docs/reviews/2026-12-21-apta-late-play.md) measured up to
34.252 ms between owner checks. 03 expired on the first diagnostic.
S486b completed playing 02/03 in 58.322/59.858 s. All six late PLAY
drains passed within 5.036 ms without stale delivery. No phase bracket
on device. All 13 targeted host cancellations passed. Both boots restored
signed s316.

[S487](https://github.com/dvucinozd/ruzina-apta/blob/61974c773ec33802876e34377efb89380defb4e6/docs/reviews/2026-12-21-apta-correlation-play.md) confirmed mixer PLAY
between correlation checks on 02/03. Drains took 0.339/1.073 ms
without stale delivery or added audio errors. 01/02 matched S485 in
32.616/58.830 s. 03 expired in the control and first trigger attempt.
Signed s316 restored and verified. Keep automatic PLAY diagnostic only.

[S488](https://github.com/dvucinozd/ruzina-apta/blob/2dbdd53701de3368bebe83168eed30ca18816194/docs/reviews/2026-12-21-apta-core-budget.md) measured 442.28/235.44 s of 05 at expiry idle/playing.
With 04 playing, 01 displayed at 33.417 s, 02 at 60.016 s (late)
and 03 expired. Completed hashes matched S485. On playing 05,
core 0/1 idle was 57%/12%. Codec used 19.038 of 21.908 s decoder
CPU. No new audio faults during measurement, one PLAY drain 0.809 ms.
Signed s316 restored and verified. Keep the serial path for now.

[S489](https://github.com/dvucinozd/ruzina-apta/blob/fb9e9589dcbc955650c2c17aea946f91ee555fe1/docs/reviews/2026-12-21-apta-mp3-preview.md) added optional MP3 waveform preview from the first eight
seconds of decoded PCM. All four first draws within 3.074 s on COM3.
Rejected provisional tempo after 03 disagreed with the reference.
01/02 matched S485 at 33.515/59.246 s. 03 expired during final work.
05 covered 241.123 of 600 s. PLAY drained in 6.553 ms and cleared in
25.597 ms. No new audio faults during measurement. Signed s316 restored.

[S490](https://github.com/dvucinozd/ruzina-apta/blob/ffc375bb9569407901cff92a96fe4e768ef18ef9/docs/reviews/2026-12-21-apta-codec-iram.md) moved six unchanged MP3 functions to IRAM (29,398 bytes).
01–03 displayed at 25.755/44.959/50.027 s while 04 played. 05 covered
314.541 s in 60 s (+30.45%). All early draws within 2.794 s. PLAY
released in 4.426 ms and cleared in 26.902 ms. No added audio faults.
Minimum sampled free internal heap 94,268 bytes. Signed s316 restored.

[S491](https://github.com/dvucinozd/ruzina-apta/blob/69e6d9ff9748b78c994293c44e37125fc1ff5b27/docs/reviews/2026-12-21-apta-host-handoff.md) matched PCM, preview and final results on all six host inputs.
The four-block FIFO took 2.02–2.29 times serial time. Full and empty
cancellation passed 100 repeats. Reject per-block transfer. No device
change. Ruzina s316 verified on ota_0.

[S492](https://github.com/dvucinozd/ruzina-apta/blob/54467c212065b116f0255e71ccb1e56ee70f0501/docs/reviews/2026-12-21-apta-batch.md) matched all six host inputs. Two reusable slots of four
blocks took 24.3% longer than serial on 05 and slowed every control.
Stop queue experiments. Web Remote verified s316 in ota_0 throughout
the handoff checks. No device change.

[S493](https://github.com/dvucinozd/ruzina-apta/blob/b973acb4d70c3169f2ce3fff06438514d137f18e/docs/reviews/2026-12-22-apta-mp3-cost.md) reconciled four archived COM3 captures for 05.
On S490 serial decoder and ingestion took 117.55 ms per second of
audio before reads or playback. Deck 2 UAC gap 5.665 s is already
inside producer service 15.007 s. Only S488 has CPU attribution.
No device changes. Web Remote confirmed Ruzina s316 in ota_0.

[S494](https://github.com/dvucinozd/ruzina-apta/blob/b2ac2972906a6230763ef4c9110bd355095fc8cc/docs/reviews/2026-12-22-apta-iram-cpu.md) measured 510.58 s idle and 315.85 s playing on 05
in 60 s with IRAM and preview. Codec took 86.7% of playing decoder CPU.
PLAY released in 6.076 ms and cleared in 24.124 ms. No new audio faults
during measurement. Signed Ruzina s316 restored and verified in ota_0.

**S495** should profile Layer III decoding versus synthesis and waveform
versus rhythm ingestion on host. Keep exact playback PCM, previews and
final results on the five exports plus mono. Compare with S494 budgets
before any P4 prototype. Host shares cannot establish P4 timing.
S490 remains the device control. The 600 s in 60 s goal and
provisional MP3 BPM remain open.
Retain audio priority, 32 KiB demand ranges, 24 MiB cap, cancellation
and Ruzina s316 recovery.
Keep prefix seek opt-in. The 60 s MP3 analysis goal remains open.
Preserve S341 and native beat-only delivery.
Keep the [S449](S449-ANCHORS.md) phase investigation closed.
[S447](S447-USB.md) verified all four USB combinations.
Keep [S445F](S445F-FOUR-BOOTS.md) as the WAV performance control.
The repeated 52 s gate remains open.

**APTA board policy, effective S471.** Restore and verify Ruzina **s316**
after each trial on the original rev103 JC1060. S471 preflight observed s316 on ota_0
(Dec 21 2026 00:19:37). Recheck before each trial. Keep historical
records and scripts separate. Do not run older restore scripts unchanged.
The signed s316.ddjota in D:/BoardEvidence/JC1060-20261030-COM3 verified
with SHA-256 4fd4b8f5e29fa7866e779ef4159682f66bb3516cd4027a1221fca261eaf8464e.
App SHA-256 0bcfdce215b17b266098904b64c1067c7847302bc8cde2c8289b1430bbb89f44.
Check boot, keep status, build identity, controller, media and idle decks on return.

S341 is the frozen M1 WAV development control. C remains the release
reference. Keep the [S363 replay](S363-AUDIT.md) and original scores.
The [S366 bar audit](S366-BAR-AUDIT.md) found six likely S341
ordinal errors and two suspect controls, including the format-sensitive
[S365 pair](S365-PAIRS.md). [S367](S367-LISTENING.md) was skipped by
request. No listener export is expected. The [S368 bass change
diagnostic](S368-BASS-VETO.md) withheld three of nine disputed bar
assignments with all eight joint passes preserved. The [S369 independent
transfer](S369-TRANSFER.md) caught zero of three supported disagreements.
The [S370 phase audit](S370-PHASE.md) found dual model support for S341
on all four large phase disputes. [S371](S371-DRIFT.md) found uncertain
global timing but exploratory PCM evidence of local tempo changes.
The [S372 host tracker](S372-TRACK.md) passed the development screen
on one known drift case with 51 unchanged deliveries. Keep S341 unchanged.
[S373](S373-TRANSFER.md) found no transfer gain on 34 live percussion
performances. Do not port S372. [S374](S374-TEMPO.md) recovered local
tempo on 28/30 live abstentions but passed only 5/9 stable controls.
[S375](S375-OCTAVE.md) preserved all 92 existing deliveries but failed
the tempo-level screen. [S376](S376-ATTRIBUTION.md) found that a fixed
median matches 46/58 nearly fixed DAT clocks but loses 19 live passes.
The [S377 held-quarter check](S377-STABILITY.md) gained eight S356
passes but confirmed both half and double tempo and filled live gaps
incorrectly. [S378](S378-FLANKS.md) kept only eight correct additions
and two half-rate errors against DAT. [S379](S379-RATES.md) found dual
support for the half-rate proposal. Keep original scores. The
[S380 native envelope comparison](S380-ENVELOPES.md) improved S356
local tempo but lost three prior passes. [S381](S381-BPM.md) added two
correct BPMs on 58 full-song abstentions and preserved all 92 existing
outputs across sets. [S382](S382-TRANSFER.md) failed transfer with six
ungradable additions and no verified gain. [S383](S383-ALIGNMENT.md)
supported 32 MIDI clocks but none of the six additions. Distant peaks
matched rhythmic subdivisions. [S384](S384-CHANGES.md) rejected known
offsets but lost 12 prior reference clocks and supported only one of
six additions. [S385](S385-MUSICNET.md) found no additions on 29
recorded classical performances. Only four of 17 supported missing
cases could pass with a constant rate. [S386](S386-DANCE.md) rejected
S381 on 44 electronic tracks with two correct additions, one half-rate
error and one unsupported addition. [S387](S387-OCTAVES.md) recovered
13 correct rates but added two octave errors despite unanimous votes.
[S388](S388-DRUMS.md) withheld neither error. Keep S341. [S389](S389-REFERENCE.md)
found Rekordbox support for both disputed chart rates and 12/13 controls.
Standalone SoundStretch resolved neither dispute. [S390](S390-GLOBAL.md)
retained both errors and blocked only one of four half-rate errors on
separate artists. [S391](S391-REFERENCE.md) found automatic Rekordbox
agreement with all four slower proposals. All chart rates exceeded
180 BPM. [S392](S392-RANGE.md) found half rates on all eight variants
above 180 but only three of four switched between 179 and 181. A hard
ceiling remains unverified. [S393](S393-STABILITY.md) found three
half-to-full changes from 181 to 186 in both APTA diagnostics. Equal
synthetic pulses also flipped contrast. [S394](S394-LAGS.md) eliminated
48 false synthetic votes but lost three correct estimates on 58 originals.
[S395](S395-COVERAGE.md) found the reference among the two linear
candidates on 54/54 stable originals. On 42 stable S341 abstentions
S387 selected 20 correctly, chose six wrong levels and withheld 16.
[S396](S396-BANDS.md) found wrong additions on both outside-band S386
abstentions. [S397](S397-FULL-BANDS.md) found 22/42 outside errors for
S387 and 19/42 for S390 on S356 abstentions. [S398](S398-TOP3.md)
covered 27/28 and 54/58 supported abstentions among three candidates.
[S399](S399-CONSENSUS.md) added ten correct first choices but also
selected one variable chart. [S400](S400-CHANGES.md) missed the
variable addition and withheld three correct ones. The path stayed
near half tempo as local peaks diverged. [S401](S401-LOCAL.md) rejected
the 6 s rule after four false vetoes. The unsmoothed 12 s comparison
kept 10/10 and withheld the unknown, with an aligned flag on just one
of four variable maps. [S402](S402-TRANSFER.md) found all nine sustained
slowdowns on separate artists only in shadow mode. No proposal changed.
Three correct additions survived alongside one half-tempo error. No
qualifying quiet breaks. [S403](S403-DOUBLE.md) identified all 34 half
clocks but also all 29 correct slow clocks. Reject doubled-peak vetoes.
[S404](S404-QUIET.md) added no local veto on 17 correct proposals
under controlled attenuation, but four became absent upstream.
[S405](S405-TRACE.md) traced three losses to changed window votes and
one to candidate refinement. All seven disputed native tempo-only
outputs already diverged at the first frequency estimate. Two have
dual model support for the reference. [S406](S406-LAGS.md) found
six of seven disputed tempo-only references at native frequency
searches two or three, including both corroborated disagreements.
[S407](S407-POWER.md) found no correction from normalized power and
quarter stability. Three correct tempo-only results would double.
[S408](S408-RATIOS.md) found no qualifying 3/2 or 2/1 competitors
on 103 separate artists and only two tempo-only deliveries. Stop
ratio selection as inconclusive. [S409](S409-STOPS.md) traced all 82
stable abstentions to first-quarter stops with the reference already
outside the initial scan. [S410](S410-CENTER.md) found 25 first and
78 top-three matches with centered correlation and the prior, but lost
two first hits on grid controls. [S411](S411-FALLBACK.md) preserved
99 deliveries but the centered retry added 22 matches, eight half
rates, two double rates and two unsupported tempos. Reject it and
keep S341. [S412](S412-CLOCKS.md) found dual model support for the
chart on one half-rate disagreement. Nine disputes and 15 matching
controls lacked stable pairs. [S413](S413-INTERVALS.md) found zero
stability recoveries after isolated edits. Beat This switched beat
level on 16 tracks including 11 chart matches. [S414](S414-PHASE.md)
found continuous madmom timing at 18/27 switches and 809/905 controls.
The same transition occurred on matching and half-rate tracks.
[S415](S415-VOTES.md) fixed six disagreements but halved one matching
rate. Reject the bidirectional rule. [S416](S416-DOUBLE.md) corrected
two of eight unpublished half rates and preserved 21 slow controls.
The seven eligible S411 deliveries contained no confirmed half error.
[S417](S417-SCREEN.md) corrected four of six half-rate S411 deliveries
and preserved three slow matches on S402 with the host model pair.
[S418](S418-NATIVE.md) missed all four fixes and lost one S417 slow
match with two-band local power. [S419](S419-TIMING.md) found overlap
with every slow-control group in relative band timing. Stop these
power and timing rules. [S420](S420-AUDIT.md) found 14 disagreements
and zero half rates among 96 graded S341 deliveries. The 14 S411
half rates were experimental additions. [S421](S421-STOPS.md)
found 30 inaccessible clocks, three search misses and 25 correct
first estimates rejected at quarter checks on S356. Keep S341.
[S422](S422-QUARTERS.md) added 11 matching BPMs on S356 and kept
all 99 prior deliveries. No additions on the five other cohorts.
[S423](S423-DJ.md) preserved all 54 prior DJ outputs and recovered
none of five abstentions. [S424](S424-WINDOWS.md) found no external
gain on 342 inputs. Both quarter Hann variants lost five S422 gains
and one added an incorrect tempo. Close window experiments.
[S425](S425-SELECTION.md) found a matching local candidate for 30/33
S356 first misses. The vote corrected 13 but made three errors there
and 31 outside. Reject it. [S426](S426-PAIRS.md) matched 24/32 errors
to comparable controls. No uniform separation. The second native
scan contained 11 of 13 S356 fixes. [S427](S427-SECOND.md) corrected
11 DAT and 14 chart estimates but proposed ten half rates and two
unknowns. Reject the rule. [S428](S428-DOUBLE.md) found all ten
half errors shared doubled-rate ranks with correct slow controls.
Close this route. [S429](S429-DJ.md) replayed 59 full DJ WAVs:
54 matching tempos, 45 passing projected grids and three joint bar
passes. [S430](S430-BARS.md) found stable but different rotations
on all nine DJ disputes. The legacy host retained every beat without
meter. [S431](S431-PUBLISH.md) withheld five disputed but also three
correct bar assignments on aligned full songs. Reject quarter voting.
[S432](S432-BEATS.md) verified opt-in beat-only native delivery
on host and mixed-provider transport tests. Defaults unchanged.
[S433](S433-COM3.md) verified native music grids, imported priority,
SYNC tempo, concurrent timing and PLAY on P4. All three boots returned
to Ruzina s312. Keep beat-only opt-in.
[S434](S434-WAKE.md) confirmed native panel delivery on a synthetic
3/4 load with imported analysis omitted in RAM. PLAY cleared faster
but work stopped later and one full draw missed 52 s. Leave wake
disabled.
[S435](S435-PLAY.md) deferred the notification to media release.
Work stopped faster but panel latency rose. Keep this option off.
[S436](S436-DRAW.md) measured Slint at 16.085 ms median against
4.530 ms for the miniature.
[S437](S437-CLEAR.md) cleared the provisional label and miniature
in time for a 31.020 ms maximum PLAY receipt on one COM3 boot.
[S438](S438-FOLLOW.md) repeated both decks over three COM3 boots.
Local clears passed. All 12 simultaneous layout transitions exceeded
50 ms and three media releases were late. Keep the feature opt-in.
[S439](S439-DEFER.md) deferred the destination scene. All 24 clears
and media releases passed on three boots. Destination confirmation
took up to 193.213 ms including diagnostic and pacing overhead.
Keep opt-in. [S440](S440-FIRST.md) measured first destination refresh on all 24
PLAY cases. Keep pacing. WAV 02 took 52.149 s and one workload USB
packet was skipped on another boot. [S441](S441-CLOCK.md) recorded no workload skip. All eight paired
scans passed 52 s but the initial control missed by 54 ms. Keep panel
timestamping diagnostic. [S442](S442-HALF.md) met 52 s on all nine WAV 02
scans but the early PCM handoff triggered only once and median paired
EOF increased. Retain the original path. The post-S442 review deferred buffer and worker profiling
until a repeatable timing or audio problem warrants it. S442 return confirmed.
Keep S341 and S379 grades fixed. Never route using references.
Earlier next steps below are historical.

## Real music quality history through S362, 2026-12-13

The [S361 local periodicity test](PRODUCT-LOCAL-PERIODICITY-20261213.md)
recovered no tempo on 63 missing results. Keep S341. S362 found overlapping
power scores. Validate ranking on separate full songs with more wrong-rate
controls before defining another publication rule.

The [S360 BPM-only recovery test](PRODUCT-BPM-RECOVERY-20261213.md)
preserved existing publications but added one wrong rate alongside
two correct ones. Keep S341. Inspect local periodicity on the 18
known correct-rate cases without sufficient section deliveries.

The [full-song audit](PRODUCT-FULL-SONGS-20261213.md) scored 119
recordings across eight tagged genres and an unknown group. Keep S341.
Overlap, missing-window and bar rotation rules failed. Next test BPM-only
recovery on the 58 abstentions and verify triple meter independently.

The [overlapping phase audit](PRODUCT-OVERLAP-PHASE-20261213.md)
preserved all passing grids but detected only two failed clips and
none of the eight paired excerpt failures. Keep S341. Collect actual
full-song failure cases before changing the final grid path.

The [S352/S353 paired WAV audit](PRODUCT-PAIRED-TEMPO-20261213.md)
found no extra results from centered correlation on eight music WAVs.
Keep the optional host patch separate. Compare beat phase at shared
timestamps across overlapping windows before changing publication.

The [S350/S351 missing-result audit](PRODUCT-MISSING-RESULTS-20261213.md)
traced all 325 abstentions to sparse quarter frequency sampling after
phase rejection. Centered correlation recovered 36 passing grids but
added 31 failures. Keep S341 and measure octave alternatives on separate
paired full songs and prefixes before considering another selector.

The [S349 timing test](PRODUCT-INTERMEDIATE-TIMING-20261213.md)
recovered three new half-tempo errors but broke 58 correct grids.
Keep S341. Prioritize diagnosing 325 missing final results across
740 development clips before testing more octave switches.

The [S348 half-tempo test](PRODUCT-HALF-TEMPO-20261213.md) preserved
151 passing grids but corrected no half-tempo errors on 200 additional
recordings. Keep S341. Check local alignment and drift of intermediate
attacks separately from deciding which pulse level is the beat.

The [S347 alternate-beat test](PRODUCT-ALTERNATE-BEATS-20261213.md)
fixed one half-tempo grid on 100 additional GTZAN recordings but slowed
a perfect grid. Keep S341. Evaluate faster and slower proposals separately
on new material. See also the [S346 tempo search](PRODUCT-MULTI-TEMPO-20261213.md).

The [S342-S345 host audit](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md)
found 42 passing grids on 140 exposed development recordings and nine
joint grid, meter and downbeat successes. Both proposed changes failed
the preservation checks. Keep the S341 decisions and investigate pulse
rate and bar position separately before another hardware trial.

## Product integration priority — 2026-12-10

The native Rust analyzer now refreshes meter when the local grid moves at
unchanged tempo. A new snapshot with an incompatible grid withdraws the old
downbeat. The desktop regression covers generated 30 s and 600 s stereo WAVs
through `apta-native analyze --music` and strict result validation.

Ruzina's [host preview branch](https://github.com/dvucinozd/Ruzina/commit/c297032ac005ed5299806cbcb0686beddb9abee1)
now exercises the stopped-deck WAV waveform/BPM preview before EOF, PLAY while a
broker read is pending, replacement, media loss and ordinary verified delivery
with a ten-minute stereo input. The adapter also checks on the RV32 target.
The [COM3 packed trace trial](PRODUCT-S293-PACKED-TARGET-20261210.md) measured
5.54 MB of free PSRAM with both decks playing and the compact workspace
allocated. The forward pass reached 1.18% of the full workload by the 60 s stop.
Deck underruns stayed at zero and the audio callback maximum reached 8,040 µs.
Keep this decoder as a host reference.

The legacy media owner now publishes an opt-in WAV prefix to the Slint
waveform and provisional BPM label. COM3 on s294 showed the first waveform
in 270–333 ms and the first BPM in 1.616–1.679 s across three loads of the
44.1 kHz fixture. In three separate 48 kHz WAV trials, the media owner
retired the preview within 0.819–1.516 ms of accepted PLAY, and the screen
withdrew it in 32.317–61.781 ms. These measurements preceded the READ(10)
overlap probe.
[Ruzina COM3 report](https://github.com/dvucinozd/Ruzina/blob/97e8f76528a721b1498d1c28e3353894a21aec71/docs/reviews/2026-12-10-legacy-wav-preview.md)

The s295 follow-up keeps the provisional waveform in the track overview and
clears the preview surfaces ahead of playback lane work. Six COM3 rounds
confirmed that accepted PLAY occurred after the stick received READ(10) and
before the PCM read returned. The media owner retired each job in
1.269–20.705 ms and the display withdrew the preview in 31.213–45.056 ms.
First waveform and BPM appeared within 300 ms and 1.467 s, respectively.
Deck underruns and USB error counts stayed flat. The board was restored to
s292. USB fault cancellation and the full-source grid and meter handoff
remain open under the [publication contract](PRODUCT-GRID-CONTRACT.md).
[READ(10) trial report](https://github.com/dvucinozd/Ruzina/blob/e23d2c4b4f57fa9e5bdfbd8736894695637add6b/docs/reviews/2026-12-10-pcm-play-overlap.md)

The [steady WAV phase host trial](PRODUCT-STEADY-WAV-PHASE-HOST-20261211.md)
investigated the two inaccurate meterless grids from the COM3 development
cohort. Whole-track tempo evidence recovered the half-tempo case. The
prototype failed the phase accuracy gate, so target testing was skipped.

The [two-band WAV phase pilot](PRODUCT-TWO-BAND-WAV-PHASE-HOST-20261211.md)
recovered accurate grids for two previous abstentions. The host gate rejected
the candidate because the strongest local phase shifted on the two previous
publications. Its shared phase still agreed with the reference throughout
those songs in a post-run diagnostic. Track phase hypotheses through all
quarters before attempting the bounded target implementation.

The [persistent-phase host pilot](PRODUCT-PERSISTENT-WAV-PHASE-HOST-20261211.md)
distinguished louder subdivisions from true synthetic phase shifts and
accepted three of the four development songs. Its ambiguity gate withheld
the fourth song because two phases retained support through every quarter.
COM3 remains gated on a passing host candidate.

The [coincident-accent check](PRODUCT-WAV-ACCENT-PHASE-TRANSFER-20261211.md)
kept the fourth song's ambiguity. On the separate 40-song Ballroom
development set the tested rule recovered no additional grids.
The host gates did not authorize COM3 measurement.

The [bar-periodicity check](PRODUCT-WAV-BAR-ACCENT-PHASE-20261211.md)
kept the fourth song's ambiguity. In separate generated ties the rule
picked the true phase when only that phase had periodic accents, and
picked the rival when only the rival did. The GTZAN development scan
provided eight two-phase comparisons and zero publication ties.

The [harmonic phrase check](PRODUCT-WAV-HARMONIC-PHRASE-PHASE-20261211.md)
selected the half-beat rival on the fourth song. Deliberately syncopated
harmonic controls reproduced that failure, and the separate GTZAN and
ASAP development pools yielded no new correct resolutions.

The Ruzina legacy Rust WAV path publishes final tempo alone when two beat
phases remain supported. On the four-song host and COM3 cohort, three grids
matched the reference at beat F1 1.000 (±70 ms). The fourth displayed
142.04 BPM with no grid or meter. All four panel updates arrived within
39 s. Across these WAVs and the ten-minute 24-bit control, PLAY during an
active read cleared the preview within 45.855 ms. The control matched the
host fingerprint but its final candidate expired at 71.622 s.
[Ruzina COM3 report](https://github.com/dvucinozd/Ruzina/blob/d54318ed70e64a21e8ab9f8892aa6d8c80ae98ba/docs/reviews/2026-12-11-legacy-wav-tempo-only.md)

The s312 follow-up skips exact digital silence during Rust PCM and FFT
processing while preserving the original timing bins. Six host receipts
matched s311 byte for byte. COM3 confirmed the ten-minute 24-bit control
at 120.00 BPM, 1,200 beats and 3/4 in 56.365 s. Its PCM processing fell
from 18.152 s to 4.222 s. Three music grids again matched the reference
and WAV 04 displayed only 142.04 BPM. Every READ(10) PLAY trial cleared
the panel within 43.420 ms. The board returned to s292.
[Ruzina s312 COM3 report](https://github.com/dvucinozd/Ruzina/blob/b3dfb1dc784ccaf3910bf461e07deb471c9cc2e2/docs/reviews/2026-12-11-legacy-wav-silence-throughput.md)

The s313 COM3 trial extended the same analysis to one continuous
ten-minute 24-bit music excerpt without its exported track grid.
Rekordbox supplied a 129.84 BPM 4/4 reference. The host and both complete
board loads reported no final native tempo or grid. Complete EOF arrived
in 57.191–57.537 s and the diagnostic reported unavailable in
61.417–61.789 s. The real-music 60 s publication goal remains open.
Both active READ(10) cancellations passed at 35.793 ms and 41.078 ms
to the panel. Signed s292 was restored.
[Ruzina s313 COM3 report](https://github.com/dvucinozd/Ruzina/blob/018b9c668f02ffc10e975d2c778b327fc06a3474/docs/reviews/2026-12-11-legacy-wav-real-music-24bit.md)

The [s314 host diagnosis](PRODUCT-REAL-WAV-HARMONIC-FALLBACK-HOST-20261211.md)
found that a small period error broke whole-track phase support and
caused the analyzer to discard its tempo estimate. A second-harmonic
fallback recovered 129.84 BPM with identical results on all six prior
WAVs. Two phases remained supported and the candidate emitted no
grid. The host grid gate failed and COM3 was skipped.

The [s315 waveform recurrence trial](PRODUCT-REAL-WAV-KICK-RECURRENCE-HOST-20261211.md)
kept 129.84 BPM and the same two possible phases. Repeated centered
kick-like waveforms selected the half-beat rival in all four quarters,
with zero matched beats against the export at ±70 ms. All six earlier
WAV receipts remained identical. The new cue was rejected on the host
and COM3 timing was not run.

The s316 Rust fallback recovers tempo when the original phase search
finds no supported hypothesis. The retry checks phase support at the
second harmonic and publishes tempo alone. Packed 48 kHz stereo S24
ingest and constant-width FFT stages reduced processing time. All six
prior WAV receipts matched byte for byte. COM3 displayed 129.84 BPM
with no grid or meter in 57.220 s and 57.537 s on the real-music WAV.
PLAY withdrew both previews in 41.361 ms and 34.649 ms. Signed s292
was restored after the trial.
[Ruzina s316 COM3 report](https://github.com/dvucinozd/Ruzina/blob/c25b24acb04affb02963cbb794f17024688e2910/docs/reviews/2026-12-11-legacy-wav-real-music-tempo-only.md)

The s317 COM3 trial reused the same analyzer on three more ten-minute
24-bit music WAVs without their exported grids. It published two
reference-matching grids at 57.267 s and 57.427 s, with beat F1 of
0.9996 and 1.0000 at ±70 ms. The third WAV reached an unavailable
result in 58.624 s, as on host. All three active READ(10) cancellations
withdrew the preview within 46.737 ms. Signed s292 was restored.
[Ruzina s317 COM3 report](https://github.com/dvucinozd/Ruzina/blob/39c3820f3d046a38a6f99edd451aa765b69690bb/docs/reviews/2026-12-11-legacy-wav-real-music-cohort.md)

The s318 COM3 follow-up recovered 123.10 BPM for WAV 02 (reference
123.08). The whole-track phase checks failed, but all four quarter
period estimates agreed closely enough to publish tempo without grid
or meter. Nine other WAV receipts stayed byte-identical on the host.
COM3 drew the final BPM in 57.571 s and 57.542 s. PLAY during active
READ(10) withdrew the two previews in 34.480 ms and 44.718 ms.
Signed s292 was restored.
[Ruzina s318 COM3 report](https://github.com/dvucinozd/Ruzina/blob/66a87c2a6feb9d6edfc5fd96226a6e016afeec21/docs/reviews/2026-12-11-legacy-wav02-tempo-only.md)

The s319 three-WAV regression reused the exact s318 image. WAV 01 and
03 retained their matching native grids (beat F1 at ±70 ms of 0.9996
and 1.0000). WAV 02 displayed 123.10 BPM without grid or meter. All
three final results were drawn in 56.331–57.970 s. PLAY during active
READ(10) hid the previews in 31.929–39.783 ms. Signed s292 was restored.
[Ruzina s319 COM3 report](https://github.com/dvucinozd/Ruzina/blob/41d1110e59aaab24c9320448d445e9b1feddfd8f/docs/reviews/2026-12-11-legacy-s318-three-wav-com3.md)

The s320 COM3 trial reused the same s318 image with deck 2 playing.
All three WAVs reached READY and remained without a native preview or
final result for 60 s. Legacy media-owner admission requires both
decks stopped. Mixer underrun counters stayed at zero. In separate
trials starting deck 2 during an active scan withdrew the previews in
37.481–45.739 ms. Signed s292 was restored.
[Ruzina s320 COM3 report](https://github.com/dvucinozd/Ruzina/blob/d714431adc05498f17e4d7c6307679698f24bc77/docs/reviews/2026-12-11-legacy-s318-deck2-playing-com3.md)

The s321 and s322 COM3 trials enabled stopped-deck native analysis
during playback on the other deck. The legacy owner guards each
background turn with 250 ms of pitch-adjusted playback reserve.
With 32 KiB high-speed USB reads, s322 processed 141.02–143.63 MB of
172.80 MB per WAV before the deadline. None of the three results
reached final BPM or grid. All active-read PLAY trials hid the
preview in 36.170–43.339 ms with zero recorded deck underruns.
The remaining limit is full-source throughput with playback active.
Signed s292 was restored.
[Ruzina s321/s322 COM3 report](https://github.com/dvucinozd/Ruzina/blob/89db9f5bbf5930cc03306f3529e0952966d43359/docs/reviews/2026-12-11-legacy-native-analysis-while-playing.md)

In the s325 COM3 trial, the legacy media owner read USB while a
lower-priority worker processed PCM. With deck 2 playing, all three
WAVs reached EOF after 59.994–60.410 s. Internal grids for 01 and 03
matched the host reference cohort and 02 remained tempo-only at
123.10 BPM. Final results arrived after 66.186–68.004 s and missed
the publication deadline. PLAY hid the previews in 35.587–44.044 ms
with zero recorded deck underruns. The slower s326 scratch copy was
reverted and signed s292 was restored.
[Ruzina parallel PCM COM3 report](https://github.com/dvucinozd/Ruzina/blob/e167e0d848d5271e4b64a784f157a190a5a12d38/docs/reviews/2026-12-11-legacy-native-parallel-pcm.md)

On 2026-12-12, s327 exercised USB and nine active worker cancellation
phases with deck 2 playing. The longest worker stop was 17.434 ms,
owner retirement 31.923 ms and panel withdrawal 46.273 ms. No task
watchdog or deck underrun was recorded. One additional USB packet
error remains open. WAV 02 expired at 70.632 s. The next performance
work must preserve cooperative cancellation and audio priority.
[Ruzina s327 COM3 report](https://github.com/dvucinozd/Ruzina/blob/e83cf9bf81ab9a2b8f6ed5c981378174237022d8/docs/reviews/2026-12-12-legacy-pcm-cancellation.md)

On 2026-12-12, e515025 batched the 48 kHz stereo S24 path, fused FFT
input stages and shared four frequency scans. Ten host receipts were
byte-identical. With the consumer's third PCM buffer, s329 displayed
01 and 03 grids in 58.425 and 58.072 s and 02 tempo alone in 59.673 s
while deck 2 played. All twelve PLAY cancellations were below 50 ms.
No watchdog warning or mixer underrun occurred. Two additional USB
packet errors need a playback-only comparison. Repeat WAV 02 under
varied load given its 327 ms margin. These are diagnostic observations
on one JC1060, with normal s292 restored. Firmware work now lives in
ruzina-apta on codex/apta-progressive-preview, report 27ecca15.

## Current continuation plan — 2026-10-31

**BOARD_AVAILABLE; NATIVE_PACKAGE_INCOMPATIBLE.** The owner confirms COM3.
The [arrival checkpoint](PRODUCT-BOARD-ARRIVAL-20261031.md) binds the passive
console observation, four backup rehashes and inherited exact-unit P4 v1.3
identity from the current consumer. No reset/flash or LIBAPTA probe ran today.
The original native minimum302/HAL and telemetry V1 cannot serve revision103;
do not lower guards, rewrite frozen contracts or invent a302 identity.
The consumer has a separate legacy IDF 6.1/Rust platform path. Start with the
[board-arrival handoff](BOARD-ARRIVAL-HANDOFF.md),
[live machine status](PRODUCT-FIRST-STATUS.json) and [Rust index](README.md).
The prior owner pause is resolved by arrival.

**RC-04B-L1 registered; next: RC-04B-L2 implementation and disarmed build/link package.**
The [legacy protocol](PRODUCT-LEGACY-IDF-PROBE-PROTOCOL.md) and
[machine registration](PRODUCT-LEGACY-IDF-PROBE-PROTOCOL.json) freeze19 new paths,
ABI version1/report168B, seven selectors, IDF6.1 legacy ownership and telemetry V2.
Native302/V1/core/oracles remain unchanged. Registration ran no code or device.
Reuse the reviewed IDF architecture and fixed no_std Rust core through a narrow C ABI.
Physical trials still require a fresh exact-unit/image match, reviewed layout/
recovery and qualified runtime capabilities. Arrival is insufficient for product GO.
RC-04A-3 is complete for adapter/link/package preparation:
[clean package result](PRODUCT-TARGET-ADAPTER-PACKAGE.md) and
[machine receipt](PRODUCT-TARGET-ADAPTER-PACKAGE.json). All five target ELF/map/
disassembly variants built once from clean pushed `489e5af`; 49 files / 39,411,271 B
and the separate audit pass. Fourteen source files, 24,174 registry files, tools
and 395 frozen bindings recheck. Seven debug/release adapter tests, six WSL package controls,
19 telemetry controls and Rust-producer/Python-parser interoperability pass.
The [implementation](PRODUCT-TARGET-ADAPTER-IMPLEMENTATION.md) supplies nominal
HAL microsecond clock, phase budgets, timing result fences and null-metric producer.
Boot idles; the retained probe entry is uncalled, single-use link scaffolding.
Package `execution_ready=false` / `NOT_QUALIFIED`; no board was flashed, booted or
measured by these LIBAPTA images. Physical execution still requires exact-unit/recovery/layout, qualified
arming/transport, reusable complete warm-up/trial scheduling, numeric verification/
digests, resident BSP/allocator/stack/error metrics and an asynchronous requester.
These are explicit remaining runtime capabilities, not implied by the ELF.
Parent RC-04, all nine PF01 allowances, model rights/provenance and product GO
remain open. Arrival and silicon incompatibility do not change the earlier
package's build/link verdict or imply a musical rejection.

### Completed continuation checkpoints and preserved dependencies

RC-04A-2 is complete:[implementation](PRODUCT-RESOURCE-PROBE-CORE-IMPLEMENTATION.md)
and [machine receipt](PRODUCT-RESOURCE-PROBE-CORE-IMPLEMENTATION.json). Registration
9ece658 preceded the standalone safe no_std crate. Copy,both projection dtypes and
four nonlinear kinds match frozen public references under four quotas:28 full
workload/schedule combinations per build. Nine integration,two internal and two
compile-fail lifetime tests pass debug/release;Clippy/fmt,19 telemetry controls and
RV32 release library build pass. This is no HAL firmware,boot or device timing
qualification. Locked cached libm0.2.16 sources match the package archive.
The accepted [RC-04 split](PRODUCT-RC04-SOFTWARE-SPLIT.md) permits host software
preparation while the physical RC-04B prerequisites remain open. RC-04A-1 is
complete: [telemetry V1](PRODUCT-TARGET-TELEMETRY-V1.md) and its offline parser
validate bounded manifests/dedicated JSONL,exact identity/order/tick/memory
relations,explicit null metrics and immutable raw evidence output. Nineteen
synthetic integrity/CLI tests pass on Windows Python3.11.2 and WSL Python3.12.3.
The example returns VALID_WITH_UNKNOWN_METRICS/NOT_QUALIFIED;no device or target
code ran. See the [implementation receipt](PRODUCT-TARGET-TELEMETRY-IMPLEMENTATION.json).
Parent RC-04 remains incomplete. RC-04A-3 now binds the nominal timer, bounded
producer and real target code generation; physical placement, calibration and
execution remain RC-04B obligations. No board guard or model activation changed.
The [detailed continuation plan](PRODUCT-CONTINUATION-PLAN-20261027.md) and
[machine plan](PRODUCT-CONTINUATION-PLAN-20261027.json) define ordered work
packages, paths, commands, validation, stop conditions and commit/push boundaries.
RC-01 is complete: mutable HS04/HS05 execution/registration/measured-run flags
now match their existing result receipts and independent AUDIT_PASS records.
Result/Markdown hashes and measured-source ancestry were checked against input
checkpoint `1913615970b5bf7bb3e4afff68d7a5788f7a8b24`. This reconciliation
changed only status/handoff documents; no new DSP or measured cases ran.
RC-02 is complete: the [HS06 measured result](PRODUCT-HOST-PROBABILITY-RESULT.md)
and [machine receipt](PRODUCT-HOST-PROBABILITY-RESULT.json) record all four cases
passing once from clean pushed source `d6644460b1a19dd77d80abad81e52a2a8b7f0b8d`.
There are38 observations/60850 certified final rows,11 selectors,eight small
compositions;all395 frozen bindings,537 parent bindings and540 worker runtime
entries pass the separate receipt audit. All resource/refusal gates pass;
52 retained files/464481B include audit,manifest and build metadata. Pending
host cancel is0.000421ms;asynchronous/product/P4 cancellation remains NOT_RUN.
RC-03 preparation is complete: [route decision](PRODUCT-ROUTE-DECISION-20261027.md)
and [probe protocol](PRODUCT-TARGET-PROBE-PROTOCOL.md) bind26 owners,nine phases,
18 consumer source snapshots and seven bounded prepared probe cases. The decision
is WAIT_EXTERNAL;all nine physical allowances and exact-model rights/provenance
remain unresolved. Consumer origin/main was fetched at4a8c660 without checkout edits.
Its platform guards prohibit resident product owner execution on Guition;
integration-check does not start those owners,and the64KiB boot probe has no
allocator. Board access alone will not close the residual product-memory gate.
Physical RC-04B still requires observed unit/revision/recovery plus qualified BSP/resident
allocator/largest-block/stack/timer/cancel capabilities and a separately frozen
probe implementation. The prepared protocol is NOT_EXECUTION_READY. No target
build,device,model or new synthetic stage ran during this source-only preparation.
After development resumes, RC-05 may record WAIT if prerequisites remain absent;
RC-06 cannot start from that decision. Avoid repeating unchanged audits or
creating another toy stage while waiting.
After HS06, prioritize the whole-pipeline resource/rights decision and exact-board
budgets before another large implementation. Hardware/rights blockers must remain
explicit; do not replace them with an unbounded series of small synthetic stages.
The existing product scope, frozen protocols/results and VERSION1.0.1 are unchanged.
The plan JSON is an initial snapshot; subsequent progress belongs in
`PRODUCT-FIRST-STATUS.json.continuation_progress`, not in rewritten plan history.

## Prior implementation handoff — 2026-10-27

**At this checkpoint, next: run the four registered HS06 cases from clean pushed source.**
The [implementation receipt](PRODUCT-HOST-PROBABILITY-IMPLEMENTATION.md) records
the opt-in caller-buffer probability/density/support adapter,selector,fixed CLI
and independent checker. Eight integration plus one new internal test pass debug/
release;700 short schedules/build,eight small HMM/grid compositions under two
quotas and two compile-fail lifetime tests pass. Old HS01-05,product-grid and
default-context controls pass;one unavailable C-oracle test stays NOT_RUN.
Host Session144B/align8,Driver960B/align8;full output arrays remain1080000B.
Final development preflight B checks35 observations/850 complete result rows,
859 pipe records/67462B;three valid checker probes and17 malformed refusals,
all four resource violations refused. Parent537 bindings and135 worker runtime
entries pass. All395 frozen registration bindings and prior sources are unchanged.
No full30000-row candidate case or registered measured pending-cancel case ran.
Commit/push this implementation before a new exclusive external build/binary/
output and exactly fixtures,full-mixed,full-no-support,cancel. Preserve all caps/
failures,then audit a separate result and commit/push before another stage.
No trained model,music,device,consumer/provider activation or release. Full-size
graph,rights/provenance,PF01 actual-board budgets and PF04 remain open.

### Completed HS06 registration — 2026-10-27

**Prior next: implement registered HS06 probability/density/support bridge.**
The [protocol](PRODUCT-HOST-PROBABILITY-PROTOCOL.md) and
[machine registration](PRODUCT-HOST-PROBABILITY-PROTOCOL.json) freeze named
`[beat,downbeat,nonbeat]` f32 input,2^-21 sum validation,ordered F64 logs with
exact zero->-Inf,global support/EOF and immutable materialized owners. At30000
rows retain360000B probabilities plus720000B densities;do not retrofit lazy
densities into the frozen HMM or reclaim its borrowed-path Workspace before HS02.
Public registration has35 cases/878 rows,35 raw assets/10536B,11 selector cases
and8 small compositions. Four input capacities/five quotas fix700 schedules per
build. Independent verifier checks2550 short density scalars,60000 long reference
rows and395 old/new bindings;this is registration math/identity validation only.
No candidate code,feature,tests or performance run is added here. Exact four
future measured cases are fixtures,full-mixed,full-no-support,cancel;the cancel
case measures a pending flag at686 units,not asynchronous or physical response.
After this registration commit/push,follow the six source paths and ordered API/
numeric/lifetime/failure/composition tests. Separate implementation receipt/push
precedes clean fixed measurement;separate audited result/push precedes later work.
Existing authorities/default/core/wire/consumer/HS01-05 and VERSION1.0.1 unchanged.
Full-size graph,rights/provenance,PF01 actual-board budgets and PF04 remain open.

### Completed full-graph readiness audit — 2026-10-27

**Prior next: register narrow HS06 probability/density/support bridge.** The
[full-graph readiness audit](PRODUCT-FULL-GRAPH-READINESS.md) confirms completed
HS01-05 host boundaries but no full trained product graph. Missing Conv/pool,
278->150/four-layer150 shapes,probability adapter and product ownership remain.
Current HMM API requires up to720000B F64 densities alongside360000B probabilities;
its borrowed path keeps the trace Workspace alive through HS02. HS05 sum tolerance
2e-6 does not imply the stricter HS02/CS02 2^-21 guard. Full affine cost is767730
MACs/row,23031900000 per600s;toy timing cannot qualify that workload.
Fresh public upstream main/tree/license/issue checks leave rights/provenance open.
Consumer origin/main remains4a8c660 with core pin25d09de;no adoption/pin change.
PF01's nine unknown budgets remain unknown;board availability is last owner report,
revision unobserved. Next registration uses public math only,explicit class/log/
support/EOF/cancel/immutable-owner contracts and materialized density accounting;
no frozen decoder rewrite,new trained execution,model selection or large port.
Full product NO_GO while gates remain open;no new musical rejection. Audit changed
documentation only;existing sources,assets,verdicts and VERSION1.0.1 are preserved.

### Completed HS05 checkpoint — 2026-10-27

**Prior next: audit full-graph coverage and open rights/resource gates.**
**HS05 is complete: artificial numerical host evidence only.** The
[result](PRODUCT-HOST-NEURAL-RESULT.md) records five fixed clean cases from pushed
`a7fad1e887172e1bb955bc8199d32f0a8e8a642d`:50 observations,91441 emitted rows
including1351 cancelled provisional rows. Each30000-row case performs2280000
affine MACs/5160000 step units;reset case adds one unit. All primitive/state/
probability/argmax/reset/work/resource/identity gates pass. Worker wall2.958–3.129s,
Session.step totals0.043889–0.057619s are for the tiny toy,not the full trained graph.
Cancel2.246270ms in AcceptRow;no final certificate/resume. Host Session352B,
Probe512B,Driver1464B;no physical peak claim. Audit51 files/307401B,347 parent
bindings and655 prebound worker runtime entries passes. Next statically compare
remaining Conv/pool/full affine/LSTM shapes and cost/lifetimes with rights/provenance
and exact-device gates before choosing/registering another implementation scope.
No trained checkpoint,new model,larger product port or corpus is enabled.

### Implementation checkpoint before measurement — 2026-10-27

**At this checkpoint: freeze/push HS-05 implementation,then five clean cases.**
The [implementation receipt](PRODUCT-HOST-NEURAL-IMPLEMENTATION.md) records the
opt-in toy affine/two-layer LSTM2/head3 kernel with exact172-unit/76-affine-MAC
rows,private state staging,atomic Commit,reset/cancel/EOF/cap fences and bounded
fixed ProbeSession. Five integration plus two internal tests pass debug/release;
480 sequence and170 probe schedules/build. HS04/HS03/grid/context release controls
pass with one C-oracle ignore NOT_RUN. Host Session352B,Probe512B,Driver1464B are
type layouts,not physical peaks. Independent fixture worker verifies46 observations/
90 rows;all four violation probes are refused. No long candidate measurement yet.
Commit/push before the five fixed clean cases,then audit/result and separate push.
No trained model or larger product port is enabled;rights/provenance,PF01 physical
budgets,full-size parity and PF04 remain open. Old authorities/assets unchanged.

### Prior registration checkpoint — 2026-10-27

**Prior next: implement registered HS-05 artificial neural primitives.** See the
[protocol](PRODUCT-HOST-NEURAL-PROTOCOL.md),[machine registration](PRODUCT-HOST-NEURAL-PROTOCOL.json)
and [public cases](fixtures/product-host-neural-hs05/cases.json). This is a toy
linear3->2/two-layer LSTM2/head3 graph,not a trained checkpoint or full product
graph. It fixes scalar f32 dot/bias/gate/state/softmax order,atomic state/output
commit,reset and bounded-work/cancellation contracts. Four artificial profiles
contain113 parameters each;28 finite raw assets/6848B bind34 primitive probes
and12 sequences/90 rows. Independent100-digit Decimal checks cover302 primitive
scalars and all90 short rows;independent scalar streams verify90000 full reference
rows. Registration validation passes;candidate implementation/tests/measurements
remain NOT_RUN. Follow six planned source paths and ordered handoff. Separate
implementation/tests/lints/commit-push precede five clean fixed measured cases
and separate audited result/push. No new runtime feature/code/dependency is added
by registration. All old authorities/assets/default/core/consumer/wire/HS01-04
remain frozen,VERSION1.0.1 unchanged. Model rights/provenance,full-size parity,
PF01 physical budgets and PF04 remain open;H1 deferred.

### Completed frontend checkpoint — 2026-10-27

**Prior next: register separate narrow synthetic neural primitives before code.**
**HS-04 is complete: synthetic host frontend evidence only.** The
[result](PRODUCT-HOST-FRONTEND-RESULT.md) records six fixed cases from clean pushed
`ee2a488ee8a309b7b8ba92407a5e648e2f79d91b`:35 validated observations,120068 rows
including14 cancelled provisional rows. Every full600s case emits30000 rows with
1270080000 complex MACs;worker wall21.604–21.701s on host. Both numeric references,
geometry/status/work/cancel/resource/identity gates pass. Session41448B,Driver44960B
are host layouts,not P4 budgets. Audit58 files/320752B,294 parent bindings and774
prebound worker-runtime entries passes;request-to-step cancel0.000360ms in Filter.
Next register small artificial linear/LSTM/softmax fixtures and scalar f32 order,
state commit/reset/chunk/cancel/storage limits before another implementation.
No trained checkpoint or full native port is enabled. Rights/provenance,PF01
exact-device budgets and product PF04 remain open;H1 deferred,VERSION1.0.1 unchanged.

### Implementation checkpoint before measurement — 2026-10-27

**At this checkpoint: freeze/push implementation, then six clean measured cases.**
The [implementation receipt](PRODUCT-HOST-FRONTEND-IMPLEMENTATION.md) records the
opt-in bounded centered frontend, explicit-stack FFT1764,144 log/difference bands,
strict streaming/cancel/EOF contracts and independent binary-pipe checker. Seven
integration tests plus one internal test pass debug/release;800 short schedules
and50 primitive schedules/profile. HS03 controls,grid and default context pass
with one C-oracle-dependent check NOT_RUN. Host Session41448B,Driver44960B;
these are host type layouts,not P4 memory qualification. Development worker checks
10 primitives and20 short streams/54 rows;full600s measurement is still NOT_RUN.
Original registration/assets/authority files remain frozen. The explicit list
contains six measured cases,as documented by the
[count erratum](PRODUCT-HOST-FRONTEND-COUNT-ERRATUM.md). Publish a separate audited
result checkpoint after the complete fixed run;do not bypass neural rights,
training independence,PF01 physical budgets or product PF04.

### Prior registration checkpoint — 2026-10-26

**Current next: implement registered HS-04 synthetic frontend.** See the
[protocol](PRODUCT-HOST-FRONTEND-PROTOCOL.md), [machine registration](PRODUCT-HOST-FRONTEND-PROTOCOL.json)
and [public mathematical cases](fixtures/product-host-frontend-hs04/cases.json).
The registration freezes centered[-882,882) geometry,FFT1764 radices2/2/3/3/7/7,
complex64 projection before magnitude,144 log bands plus lag1 positive differences,
streaming/EOF/row-time/history/cancel contracts and independent binary-pipe checking.
The derived FIR rounding envelope is<1.948071;new amplitude2 probes keep the same
CS-02 tolerances. No clipping or implicit extension of older evidence.118 public
assets/929484B cover10 analytic/direct FFT probes,20 short streams and4 full
reference class schedules. Independent140 Decimal FFT anchors,93 selected bands,
120000 reference rows and hash/shape/finite/coordinate checks pass.
**Candidate implementation/tests/measurements are NOT_RUN.** Follow the six code
paths and ordered handoff;tests/lints plus implementation commit/push precede the
six fixed clean measured cases and separate aggregate result/push (see the
[count erratum](PRODUCT-HOST-FRONTEND-COUNT-ERRATUM.md)). HS03 and all
old core/default/consumer/wire sources remain immutable. This synthetic addendum
does not close model rights/provenance,PF01 physical budgets or product PF04.

**HS-03 is complete: synthetic host bounded resampler evidence only.** See the
[protocol](PRODUCT-HOST-RESAMPLER-PROTOCOL.md),
[implementation](PRODUCT-HOST-RESAMPLER-IMPLEMENTATION.md) and
[result](PRODUCT-HOST-RESAMPLER-RESULT.md) ([JSON](PRODUCT-HOST-RESAMPLER-RESULT.json)).
The six fixed cases ran once from clean commit
`837b6acd5d366cb00627053a104e3762b09316e1`, with107 validated observations
(102 short cases,four600s streams,cancel). Full source/input/output hashes match
frozen scalar references; each600s stream emits exactly13230000 samples with
859950000 MACs. Host driver wall was3.880–4.229s including generated source and
hashing overhead,not frontend/neural/audio-codec work. Ring260B,tables76960B;
host Session368B,Driver5856B including4096/1024B stream buffers. No full-song PCM
or output retained. Asynchronous cancellation was0.002790ms in Convolve; lexical
scope end0.000133ms is not heap/device reclamation. All caps unchanged;58 files/
406115B,165 parent bindings and loaded runtimes/toolchain were audited.

Six new tests pass debug/release with6120 fixture/schedule combinations each.
Waveform6,waveform_result5,default-context5 controls pass;five C-oracle-dependent
checks stay ignored/NOT_RUN. fmt/focused Clippy/build/Python pass. All default/
core/consumer/wire/HS01/HS02 sources and VERSION1.0.1 remain unchanged.

**Next software step: separate synthetic frontend registration before code.**
Specify centered Hann/FFT1764/filter/log/difference geometry,analytic/DFT oracles
and the actual unclipped FIR-output amplitude envelope; CS-02's FFT bound for
windowed PCM in[-1,1] must not silently cover larger FIR outputs. No frontend,
FFT,model,music,device,provider or release ran. Model rights/training independence
and PF-01 exact-device budgets stay open; board unavailable,revision unobserved.
Product PF-04 remains NOT_RUN,no large port enabled,H1 deferred.

**HS-02 is complete: synthetic host postprocessor evidence only.** See the
[protocol](PRODUCT-HOST-GRID-PROTOCOL.md), [implementation](PRODUCT-HOST-GRID-IMPLEMENTATION.md)
and [result](PRODUCT-HOST-GRID-RESULT.md) ([JSON](PRODUCT-HOST-GRID-RESULT.json)).
The six fixed cases ran once from clean implementation commit
`1196e5459406d4179793d53a535d516577f28436`, with55 validated observations
(50 fixtures, four600s supplied-path cases and pending cancel). Full path-to-grid
step loops took0.568–0.692ms on host; scratch24576B, generated owners444528/444558B.
This excludes full-case HMM/neural/audio inference. Pending-cancel service at
CheckResiduals was0.000112ms; scratch drop0.000916ms, separate from asynchronous
or product timing. All registered caps stayed unchanged.58 files/322896B,
170 parent bindings and every worker runtime were audited. No model/music/device,
provider or release ran. HS-01/core/consumer/wire/default sources and VERSION1.0.1
remain unchanged; full product PF-04 is NOT_RUN.

Eight new tests pass per debug/release profile, including250 fixture/quota pairs,
nine-phase cancellation/reuse, ten native/wire positives, two small HMM compositions
and output lifetime. HS-01 controls13 per profile, product-grid12 and default-
context5 pass; one existing C lifetime oracle comparison stays ignored/NOT_RUN.
fmt/focused Clippy, release build and Python compile pass.

**Next product prerequisites:** affirmative code/checkpoint rights and actual
checkpoint training/recording independence, plus PF-01 exact-board budgets once
JC1060P470C_I_W_Y becomes available. Further frontend/model/native component work
needs a separately scoped registration. No large port or model/corpus/provider
activation follows from HS-02; H1 stays deferred and older verdicts stay frozen.

The [public rights/provenance review](PRODUCT-COMPACT-RIGHTS-REVIEW.md)
([receipt](PRODUCT-COMPACT-RIGHTS-REVIEW.json)), committed at
`701c44222e6304128b23a1c1c6728248a4cc75f7`, confirms the pinned BeatNet+ head and
checkpoint blob are unchanged. No affirmative code/checkpoint grant or actual
checkpoint-specific training manifest was found in the examined public evidence.
License issue4 is open with two non-owner comments. The publisher article terms
and reported training families do not close those exact-artifact gates. No weight,
model, audio, formal holdout or device was opened/executed; no external message
was sent. LICENSE_UNRESOLVED, INDEPENDENCE_UNRESOLVED and PF01
NEEDS_MEASUREMENT remain open. The owner authorized this public review and the
separate mathematical synthetic registration; product PF04 remains NOT_RUN.

**HS-01 is complete: synthetic host evidence only.** The
[registered protocol](PRODUCT-HOST-HMM-PROTOCOL.md),
[implementation receipt](PRODUCT-HOST-HMM-IMPLEMENTATION.json) and
[result](PRODUCT-HOST-HMM-RESULT.md) ([JSON](PRODUCT-HOST-HMM-RESULT.json)) bind the
opt-in decoder and five fixed generated cases, measured from clean commit
`7cd081f15f7e5a77af59f5bbd61c0158c65ac171`. All 5 passed; full3/full4 worker wall
was 14.628/16.634 s, full4 trace payload 16575840 B, cancellation request-to-return
0.002772 ms and separate workspace drop 1.439928 ms. These are host observations,
not P4 or musical qualification. Fixed operational caps and all four negative
probes passed; 155 parent bindings, 129 runtime files per worker and 51 output files
(184301 B) were audited. 13 debug + 13 release tests and 12+5 controls pass;
one existing C-lifetime oracle comparison stays ignored/NOT_RUN. Default/core/
consumer/wire behavior and VERSION1.0.1 remain unchanged.

**Next product prerequisites:** BeatNet+ code/weights rights and checkpoint training
provenance, plus PF-01 exact-board budgets once JC1060P470C_I_W_Y is available.
Product PF-04 remains NOT_RUN; no neural/corpus run, large port or provider
activation follows from this host PASS. Other component work needs a separately
scoped registration. H1 stays deferred. Older authorities and rejections remain
frozen; see the result for the retained prelaunch/build-path incident and limits.

The [static binding follow-up](PRODUCT-COMPACT-BINDING.md) and
[receipt](PRODUCT-COMPACT-BINDING.json), from source base
`0a4fa2d39b09368923fbb1a9256bf87c42630215`, close finite-value inspection:
767125 raw f32 values in seven storages/22 contiguous tensor views, zero NaN/Inf,
confirmed independently from IEEE754 exponent bits. Raw scalars were decoded;
no framework tensor/model was constructed, no pickle callable or inference ran.
The owner confirms JC1060P470C_I_W_Y is not available; PF-01 remains
NEEDS_MEASUREMENT, without selecting another board/port or observing chip revision.
The examined upstream tree/README/config/repository metadata do not establish an
affirmative BeatNet+ code/weights license. Git blob lineage is bound, but declared
training datasets/config are not a checkpoint-specific training manifest.
LICENSE_UNRESOLVED and INDEPENDENCE_UNRESOLVED remain open; no external message
was sent, no alternative model/offload selected. Next requires those proofs and
actual device budgets, not another generic runtime audit. PF-04 stays NOT_RUN.

CS-02 now completes the [static resource/oracle freeze](PRODUCT-COMPACT-RESOURCE-ORACLES.md)
and [machine receipt](PRODUCT-COMPACT-RESOURCE-ORACLES.json) from source base
`76b4f2aa9570b808633eaba5d9d385fd9f9ebe15`.
Seventeen public mathematical assets (582129bytes) and a manifest are bound to
the stdlib generator/verifier. Independent Decimal80/rational checks cover six
FIR phases,4356 interval pairs,19635 graph states,144 filters and four tiny HMM
examples. Regeneration is byte-identical; five corruption cases are refused.
These checks execute no candidate frontend/FFT/Viterbi, neural model or corpus.
The actual sparse graphs have13440/17920 edges; the longest winner4 schedule
requires2016000000 predecessor updates. Declared memory scenarios are18107834
bytes with actual phase reclamation/single graph or21583819bytes with separate
buffers and both resident graphs, before unqualified product owners/overheads.
Neither is measured peak or an approved budget. Fixed coefficient, prior, scalar
oracle and future primitive parity rules do not establish target kernel parity.
At CS-02, BeatNet+ rights, finite tensor values/training provenance and physical
internal/PSRAM/storage/placement/cleanup evidence remained open. The subsequent
finite PASS and confirmed device unavailability are recorded above. PF-04 is
NOT_RUN, H1 stays deferred, and a large port/provider activation remains gated.

The owner confirms compact P4 candidate specification before physical measurement.
The [CS-01 design](PRODUCT-COMPACT-CANDIDATE-SPEC.md) and
[machine specification](PRODUCT-COMPACT-CANDIDATE-SPEC.json), from source base
`c5a3dea0adfda497add11aba23f8b440a1a0939a`, propose one BeatNet+ main branch,
bounded frontend and checkpointed deterministic HMM, followed by one strict
full-source regular MODEL grid. Unsupported timing/meter support abstains and
remains in the denominator; no rejected piecewise decoder is revived.
Fourteen pinned public source blobs and one checkpoint digest/22 tensor metadata
records bind the design. Independent source arithmetic closes144 bands/288 features,
FFT1764,767125 parameters and3068500 FP32 weight bytes. No model import, pickle
callable, tensor deserialization, inference, training, corpus or device run occurred.
This is not a selected production model or completed PF-04 experiment registration.
The neural part alone needs23.03 billion MACs per600s; the proposed largest
checkpoint/parent/score payload is16515840bytes before other live owners.
Neither is a target throughput or whole-device peak result. BeatNet+ rights,
finite weights/training provenance, coefficient/graph/parity assets and actual
memory/storage/placement/cleanup budgets remain open. CS-02's subsequent static
completion is recorded above; PF-04 implementation, a large port and physical PASS remain gated.

PF-03 completes the permitted [whole-pipeline static inventory](PRODUCT-FEASIBILITY.md)
and [source/arithmetic receipt](PRODUCT-FEASIBILITY.json) from source base
`dee7214603939085d5d34d1919a4582395b08e6b`.
The existing host retention strategy is NO_GO_AS_IS: one600s/22050Hz mono f32
signal takes52920000bytes, exceeding the documented32MiB PSRAM before model
costs. This does not prove a redesigned bounded implementation impossible.
Beat This! source-default transformer scenarios are conditional: exact final0
checkpoint hyperparameters and isolated model peak remain UNKNOWN. Eight pinned
program sources and two weight metadata records were inspected; no weight
contents, inference, corpus, package installation or new Rust/device test ran.
BeatNet1/DD-05 remain rejected; CT-05 remains operationally INVALID, musical NOT_RUN.
The recommendation was to specify one compact bounded P4 candidate in this repo,
retaining Beat This! as offline reference. The subsequent owner direction and
proposed design are recorded above; the original audit receipt remains unchanged.
No training, quantization or offload is selected. PF-01 stays NEEDS_MEASUREMENT;
PF-03 product GO, a large port and PF-04 implementation remain gated. H1 stays
deferred until an explicit PF-04 need. Mutable progress is recorded in
[PRODUCT-FIRST-STATUS.json](PRODUCT-FIRST-STATUS.json).

PF-02 completes the [grid/meter/publication contract](PRODUCT-GRID-CONTRACT.md)
and [machine receipt](PRODUCT-GRID-CONTRACT.json) from source base
`2055487efbc07d865b499f24c69d8a829afaf30f` plus12 new public
[native geometry tests](../../rust/tests/product_grid_contract.rs).
The contract keeps source/Q32 ownership and signed ordinals, exact MTRD binding,
full-source/capacity and selected-tempo constraints, separate M/D/E/UNKNOWN
denominators, and reference-free future witness selection. First5s progress must
not occupy the accepted TrackAnalysis slot before FINAL; that separate progress
owner remains future integration work. Fixed48000Hz/short-source evaluators
cannot silently process44100Hz/full-source inputs. No old scorer or result changes.
All48 tests per debug/release profile (12 new/36 existing), fmt and focused
Clippy pass. No new detector, consumer build/activation, corpus or device run.
PF-01 remains NEEDS_MEASUREMENT. PF-03 may only perform the bounded static
source/public-aggregate prework permitted by PF-01; its product route completion
and a large port still require the unresolved memory/placement/device budgets.

PF-01 completes the [static resource inventory](PRODUCT-BUDGETS.md), with
[budgets and evidence](PRODUCT-BUDGETS.json), from source base
`9ae4927d55a476d1f590e42fd486494ed13660aa` plus the bound new
[accounting probe](../../rust/examples/product_budget_probe.rs).
The user selects first useful waveform/BPM<=5s, final grid<=60s and cancel<=50ms,
on JC1060P470C_I_W_Y. Silicon v3.2 is presumed, not observed. Host canonical
planning, RV32 compile/layout and independent arithmetic close four10-minute
profiles. At48kHz, FPC32768 native accounting is807890bytes; with the declared
consumer bank/scratch overlap scenario898890bytes, excluding controls, retained
copies, neural costs and other product owners. Neither is a whole-device peak.
Internal/PSRAM/storage/stack and placement budgets remain UNKNOWN; PF-01 stays
NEEDS_MEASUREMENT and large product ports remain blocked. The PF-02 contract
completion is recorded above. No DSP, inference, consumer
activation or physical qualification follows this compiler/accounting evidence.

PF-00 now completes the [first product scope](PRODUCT-SCOPE.md), with
[mutable phase status and source bindings](PRODUCT-FIRST-STATUS.json), inspected
from clean pushed source`0f19ec768ffcdcd30e579ef1265fb1809ad807c4`.
The user selects waveform/BPM/beatgrid/meter first, with key/calibrated confidence
later, and a maximum whole-source duration of600seconds. The existing direction
is standalone stopped-deck M1/P4 analysis with playback cancellation and preserved
accepted generations. The initial engineering profile is mono/stereo44100/48000Hz,
40..300BPM and one full-source3/4 or4/4 meter, within existing8-segment/3072-explicit-
beat capacities. MP3/FLAC decoded-PCM integration remains required; the first
vertical test may use WAV. These are scope decisions and source facts, not new
DSP, musical or physical qualification. Consumer origin/main remains inspected
at`4a8c660183910b0950ae7ddabce9e8b395a2f10d`, without changing its checkout or pin.
PF-01's approved timing targets and remaining memory/device gates are recorded
above; pending physical evidence remains UNKNOWN. Real execution stays NOT_READY.
H1-P/H1-Q stay deferred until PF-04
selects the needed runtime scope. Original registrations/results remain unchanged;
native M1 delivery and full C replacement retain separate completion criteria.
The plan JSON records initial NOT_RUN states; PRODUCT-FIRST-STATUS.json owns
subsequent progress. The records below retain preceding implementation history.

The user-requested [detailed implementation plan](DENSE-DECODER-IMPLEMENTATION-PLAN-20261023.md)
and [machine-readable plan](DENSE-DECODER-PLAN-20261023.json) define DD-00 through
DD-10. DD-00 now passes the [input audit and consumer inventory](DENSE-DECODER-P4-CONSTRAINTS.md):
all 300 payload/metadata/event files, geometry, coverage and legacy events verify.
The [aggregate evidence](DENSE-DECODER-DD00-20261023.json) binds the exact source
and consumer documents. Product RAM/latency budgets remain UNKNOWN; physical P4
is unmeasured. DD-01 now registers the [experiment](DENSE-DECODER-EXPERIMENT.md)
and [fixed protocol](DENSE-DECODER-PROTOCOL.json), bound to the completed DD-00
checkpoint and original plan. Protocol SHA-256:
`5dc1241087a08663b06766f91faade5a5758f9791fd85e0077c62e78d5a186fd`.
DD-02 now implements the [pure host decoder and generated checks](DENSE-DECODER-DD02-20261023.md):
33 new/181 total Python tests and 37 unchanged Rust controls per debug/release
profile pass. Full-size generated calls take 1.023..1.120 s, with 3564000 bytes
of live score/parent payload and process RSS at most 25000 KiB. This is generated
implementation evidence only; no real-logit decoding, musical scoring or P4 claim.
DD-03 now implements the [isolated construct/evaluate runner](DENSE-DECODER-DD03-20261023.md),
source/runtime/input binding, candidate freeze before label loading, three unchanged
scoring paths and Linux parent/worker resource enforcement. All 31 new/212 total
Python tests and 37 unchanged Rust controls per debug/release pass. Generated
fixtures only; no real-logit decoding or musical verdict. The real-cohort CLI
requires the DD-04 component-bound preflight JSON.
DD-04 now passes [independent replay and complete generated operational preflight](DENSE-DECODER-PREFLIGHT.md).
The [preflight JSON](DENSE-DECODER-PREFLIGHT.json) binds the exact implementation:
14 new/226 total Python tests, zero skipped, and 37 unchanged Rust controls per
debug/release pass, with fmt, focused Clippy and no-default-features check.
Five full-size generated cases replay exactly; maximum child RSS is 31932 KiB,
construct time 1.194 s and verifier time 3.191 s. Actual process-separated
construct/verify/evaluate and negative resource checks pass on generated inputs.
The decoder and registered protocol bytes remain unchanged. Evaluation now
requires successful independent verification before reference-label loading.
DD-05 now completes the [single registered real development attempt](DENSE-DECODER-DD05-20261023.md)
on clean source `8e27cf1495cc5d496a3c251b0e5c825c56dc81d6`.
All 100 candidates freeze and independently replay before scoring 100 sources /
600 windows (401 complete / 199 incomplete reference contexts). Integrity and
resources PASS; the musical verdict is **REJECTED** (11 of 16 gates fail).
Nominal joint improves 187 -> 190 and complete 178 -> 182, with 10 joint fixes
and 7 breaks. Actual joint falls 101 -> 9 and complete 97 -> 8; beat/downbeat
F1 also decrease. Exact metrics, paired changes, genre aggregates and identities
are in the [aggregate evidence](DENSE-DECODER-DD05-20261023.json).
The [post-hoc interval diagnosis](DENSE-DECODER-DIAGNOSIS-20261023.md) now exactly
replays all 600 saved actual scores on clean audit source
`dc18bd147885e28c1c8195b86d1381bd578fdea1`; 40 focused Python tests pass.
All 95 actual joint breaks are known-period-only errors. Refinement crosses the
arithmetic 1% tolerance favorably for 787 intervals and unfavorably for 490;
3087 failures already have an out-of-tolerance row term. The 20-ms lattice and
the independent post-DP offsets both need attention. Reference/local-median
self-consistency also requires explicit treatment; no old gate is relaxed.
The [large-tail audit](DENSE-DECODER-TAIL-20261023.md) now replays the same 600
scores on clean source `e452a843cbaae43956a3366050e83d4f24e41687`; 50 focused
Python tests pass. All 95 actual regressions contain only <=5% known-period
errors (452 errors / 977 intervals), with no half/double-family tail. Global
large errors include skipped annotated events and remain a separate limitation.
The [coupled-time implementation plan](COUPLED-TIME-IMPLEMENTATION-PLAN-20261023.md)
and [machine-readable plan](COUPLED-TIME-IMPLEMENTATION-PLAN-20261023.json) propose
bounded joint timing of original decoded neural events, with final-interval
regularity and fixed event/downbeat topology. This explicitly changes the input
contract in a new hypothesis; it is not a retry or amendment of rejected v1.
CT-00 now registers the [synthetic numerical contract](COUPLED-TIME-SYNTHETIC-PROTOCOL.md),
[fixed protocol](COUPLED-TIME-SYNTHETIC-PROTOCOL.json) and
[candidate schema](COUPLED-TIME-CANDIDATE-SCHEMA.json), before solver implementation.
Protocol SHA-256:
`5f23a96330e7852f9dcb21b6273acf258e7252177da9bef53ceb9e3bea1afced`.
The [registration checks](COUPLED-TIME-CT00-20261023.json) validate seven generated
contract examples, reject forty invalid schema/strict-JSON examples and verify
seven bound document hashes. Those registration checks are documentation/schema
evidence only. The contract fixes float64 operation order,
box constraints, stopping limits, rounding, abstention and technical-failure rules.
CT-01 now implements the [pure solver and independent tiny oracle](COUPLED-TIME-CT01-20261023.md).
All 23 generated tests pass, with zero failures/errors/skips, 29 exact rational
oracle comparisons for N1..8 and three N3072/window8 arithmetic cases. The
[aggregate receipt](COUPLED-TIME-CT01-20261023.json) binds component/test hashes;
45 returned instances also pass the registered JSON schema. The routine suite
is wired into the combined runner, whose full C/Rust matrix was not run here.
CT-02 now passes [independent exact replay and supervised generated preflight](COUPLED-TIME-CT02-20261023.md).
All 37 focused Python tests pass (23 CT-01 controls plus 14 new, zero skips).
All 21 generated candidates freeze and replay byte-for-byte; 141 corrupted saved
leaves/containers plus additional type/JSON/hash corruptions are rejected.
Actual timeout/RSS/output, descendant accounting/group termination and live-orphan
negative checks pass. The [aggregate evidence](COUPLED-TIME-CT02-20261023.json)
binds exact components and logs. Maximum supervised source time is 11.216s,
source self RSS 20308 KiB and supervised process RSS/HWM 36176 KiB, within the
registered 60s/262144 KiB limits; total attempt output is 1359576 bytes.
These are generated host measurements only; no neural-pipeline/P4 qualification.
CT-03 now records the [exposed-development scope and independence decision](COUPLED-TIME-DEVELOPMENT-PROTOCOL.md)
and [fixed development protocol](COUPLED-TIME-DEVELOPMENT-PROTOCOL.json).
Protocol SHA-256:
`681fb6f20eb93b2817b7feee683e6f442c142573fe9e4c4860875b209237d4d6`.
The [CT-03 evidence](COUPLED-TIME-CT03-20261023.json) binds the private inventory
and separate label-free input manifest. All 643 existing artifacts verify;
6095 original beats and 1851 exact downbeat ordinals cover the same 100 sources /
600 windows. Original event/geometry records and the baseline report index were
read; labels and per-source score values were not parsed. Audio, dense payloads,
model/runtime and per-source score bytes were hashed without decoding/inference.
The old baseline and all 16 musical gates remain fixed. Independence is explicitly
UNRESOLVED, with no independent cohort selected; a later pass on this exposed
cohort is diagnostic-only. CT-03 registers scope, not real execution permission.
CT-04 now implements the [separate construct/verify/evaluate runner](COUPLED-TIME-CT04-20261023.md).
The [operational receipt](COUPLED-TIME-CT04-20261023.json) binds the exact runner,
tests and logs. All 53 focused tests pass (23 CT-01, 14 CT-02, 16 CT-04), with
no skips/failures/errors; the additional stdlib routine suite passes 16 tests.
Canonical unchanged mir_eval scoring runs in a separate generated evaluation
process after construction and independent verification with labels absent.
Label changes leave candidate bytes unchanged. Partial/corrupt/stale inputs,
missing verification, baseline drift, overwrite and parent resource failures
are rejected. The CT-02 21-case numerical/process preflight is repeated.
The two-source/four-window canonical attempt uses 478659 bytes; phase times are
3.261/3.743/6.969s and maximum observed process RSS/HWM is 108968 KiB.
These are generated host values, not a real musical result or P4 qualification.
CT-05 now closes the [single exposed diagnostic attempt](COUPLED-TIME-CT05-20261023.md)
on clean pushed source `362b6fa54ca3903794a34729d66bb5b7b202a446`.
Construction freezes all100 candidates/600 windows; all6095 original beats are
retained. Independent verification completes56/100 sources before the fixed
1800-second phase ceiling stops it: **INVALID; whole-cohort verification INCOMPLETE**.
There is no verification completion envelope and evaluation was never invoked.
No real labels or musical scores were parsed; this is no musical rejection/pass.
The [aggregate receipt](COUPLED-TIME-CT05-20261023.json) binds exact identities and
resources. Supervised construct/verify wall times are1699.345/1800.045s, with
maximum observed process RSS/HWM21212/22204KiB. Retained attempt output is11934333bytes.
Closeout rechecks100 candidate hashes/1653 bindings and finds zero runner processes.
The source/remote SHA still match before result edits; the implementation is unchanged.
The [read-only cost diagnosis](COUPLED-TIME-COST-DIAGNOSIS-20261024.md) now identifies
whole-cohort provenance checks repeated inside every verify worker. One current
instrumented pass over1524 frozen paths takes19.615s; saved successful verify
workers average30.377s including provenance/runtime work. These are operational
timings, not isolated numerical or neural-inference costs. All836 retained attempt
files rehash identically before/after; no constructor/verifier/scorer is imported.
The [aggregate audit](COUPLED-TIME-COST-DIAGNOSIS-20261024.json) and
[ordered repair plan](COUPLED-TIME-RUNNER-REPAIR-PLAN-20261024.md) specify a separate
v2 runner with parent whole-cohort boundary checks, bounded selected-source worker
checks and a full100-source/600-window generated preflight on realistic source/storage
fixtures. Code and old contracts/results remain unchanged at this audit checkpoint.
R0 now registers the [v2 operational contract](COUPLED-TIME-RUNNER-V2-PROTOCOL.md),
[machine protocol](COUPLED-TIME-RUNNER-V2-PROTOCOL.json) and
[record schemas](COUPLED-TIME-RUNNER-V2-SCHEMA.json) before implementation.
Operational protocol SHA-256:
`9c252c0734c43d3856146b2915648e6273d38060edf635fce717298131a2370e`.
The [R0 registration receipt](COUPLED-TIME-RUNNER-V2-R0-20261024.json) verifies15
document bindings and13 immutable components, accepts14 generated record examples,
rejects270 malformed shape/type/fixture-semantic examples and4 duplicate/nonfinite
JSON examples. These are documentation/schema checks, not runtime or resource tests.
The contract fixes parent entry/exit audits, selected-source worker checks, strict
context/upstream chains, v2 envelopes, canonical evaluator reuse and full100/600
generated preflight with unchanged caps. V2 code/tests/preflight and authorization
remain absent; no real/private input, numerical replay or scoring was run at R0.
R1/R2 now implement the [separate v2 runner and R3 generated checks](COUPLED-TIME-RUNNER-V2-R3-20261024.md).
The [component-bound receipt](COUPLED-TIME-RUNNER-V2-R3-20261024.json) records76
distinct focused tests/99 evidence executions with zero failures/errors/skips. All13
immutable scientific/evaluation/support components match registration. Both
construct/verify selected workers access only their source at1/10/100 fixture
sizes; whole-cohort checks remain at parent boundaries. Actual malformed/stale/
mutation/resource/orphan cases fail closed. Canonical generated evaluation uses
the unchanged legacy evaluator after full v2 verification with labels absent.
These operational fixtures use two sources/four windows; the100-source access
unit cases do not constitute R4 or demonstrate whole-cohort throughput.
The [R4 preparation](COUPLED-TIME-RUNNER-V2-R4-PREP-20261024.md) now adds the
generated-only100-source/six-window campaign driver and bounded test access counters.
Its [component receipt](COUPLED-TIME-RUNNER-V2-R4-PREP-20261024.json) records23
repeated v2 regressions plus6 driver checks, including a canonical2-source/12-window
three-process fixture with labels withheld. The driver binds a full tracked repair
archive, exact source/input/output storage classes and the retained canonical
runtime. Immutable scientific code, metrics, gates and caps remain unchanged.
The [single full R4 campaign](COUPLED-TIME-RUNNER-V2-R4-20261024.md) now closes
**INVALID** on clean pushed repair source `bc3ced8fc2e28185c5ed255423d52ad7bd80a94a`.
Its [aggregate receipt](COUPLED-TIME-RUNNER-V2-R4-20261024.json) retains80 local
construct PASS records/candidates, but no cohort completion. The parent rejected
a runtime identity change: Ubuntu unattended-upgrades replaced libz.so.1.3 during
measurement. The phase stopped after622.951s, with20788KiB maximum observed RSS;
no cap was exceeded and no numerical failure was reported. Verify/evaluate are
NOT_RUN; generated labels remain withheld and no subset was scored. All13 immutable
scientific components and the prepared23-component identities remain unchanged.
The [runtime stabilization checkpoint](COUPLED-TIME-RUNNER-V2-RUNTIME-PREP-20261024.md)
now passes74 fresh generated tests, zero failures/errors/skips. Its
[preparation receipt](COUPLED-TIME-RUNNER-V2-RUNTIME-PREP-20261024.json) binds25
code/test components and a copied runtime with13 read-only mounted roots. Actual
host replacement, snapshot tampering, runtime mutation, canonical scoring and
resource/isolation checks pass. All994 prior R4 artifacts remain unchanged.
The generated-only driver requires this exact snapshot and actual RO mounts;
security updates remain enabled and all13 scientific components stay frozen.
The [distinct frozen-runtime R4 campaign](COUPLED-TIME-RUNNER-V2-R4-FROZEN-20261024.md)
now qualifies **GENERATED_OPERATIONAL_PREFLIGHT_PASS** on clean pushed source
`99e0ca3f308a4c9555c5e357918f4b038f70e200`. All100 sources/600 windows complete
construct, independent verify and canonical evaluate in separate supervised
processes; the phases take833.559/830.242/136.599s, with maximum process RSS/HWM
115924KiB and12039827bytes of recorded operational output. All original source/
phase/RSS/output limits pass. The [aggregate evidence](COUPLED-TIME-RUNNER-V2-R4-FROZEN-20261024.json)
and [new v2 preflight token](COUPLED-TIME-RUNNER-V2-PREFLIGHT.json) bind25 code/test
components, exact1046-file repair archive, read-only runtime and unchanged
Windows-source/Linux-observation/output topology. All15 operational gates pass,
with74 retained preparation tests and210 independently validated emitted records.
The generated scientific verdict is REJECTED (14/16 gates), with one paired OLS
meter regression and one downbeat regression; no threshold was retuned. The saved
cases need read-only diagnosis before a new scientific scope. Static inspection
also confirms a support-counter blocker: score_points emits only complete-context
counts, while the real evaluator requires an absent incomplete counter to equal199.
The generated clone's missing-key default0 is not evidence of zero unsupported
windows:400/600 contexts are complete and200 are not. No scorer/protocol is changed.
All994 prior generated failure artifacts remain unchanged. No real authorization
is created; production settings still reject dispatch without that separate scope.
The [completed R5 saved-generated audit](COUPLED-TIME-R5-AUDIT-20261024.md)
now traces both regressions to one window: candidate tempo, event membership and
downbeat topology remain valid, but a fitted OLS anchor before the window causes
unsupported_projection before meter extraction. All100 source topologies and600
saved window/counter records verify; two canonical projection replays suffice.
The [aggregate](COUPLED-TIME-R5-AUDIT-20261024.json) records615 rechecked bindings,
19.236s supervised wall,31668KiB max observed RSS and zero new candidates/scoring.
Support accounting confirms400 complete/200 incomplete contexts; the absent
serialized counter is not zero unsupported support. Historical real-runtime
metadata remains NOT_AUDITED; no real inputs or reference manifest were opened.
C0 now registers the [support-metadata-only amendment](COUPLED-TIME-SUPPORT-METADATA-AMENDMENT.md)
and [isolated metadata runner contract](COUPLED-TIME-RUNNER-V2-METADATA-PROTOCOL.md).
The [C0 receipt](COUPLED-TIME-METADATA-C0-20261024.json) records16 passing generated
schema/contract tests,27 bound documents,nine distinct record formats and24 required
future operational gates. All25 R4 component files and13 immutable dependencies
remain unchanged. New schemas reject missing/ill-typed/nonconserving counters,
old/mixed records and broken context/proof/payload links. These are document/model
checks, not an implemented evaluator, runtime qualification or a new data run.
The [C1 checkpoint](COUPLED-TIME-METADATA-C1-20261024.md) now implements the isolated
support helper, versioned evaluator and separate metadata runner. Its
[aggregate receipt](COUPLED-TIME-METADATA-C1-20261024.json) binds26 new focused tests
plus16 unchanged C0 controls (42 PASS, zero skips), code/log hashes and the exact
read-only runtime. Small generated canonical scores preserve all old values and
gates after the six registered additions. New runtime checks validate actual
proof/payload/detail hashes and reject mixed records, nonconserving counts and
role/support leaks. All25 old R4 files and13 immutable dependencies remain unchanged.
The [C2 preparation](COUPLED-TIME-METADATA-C2-20261024.md) now adds the separate
canonical bootstrap, generated driver, fixed runtime launcher and exact metadata
comparison utility. Its [receipt](COUPLED-TIME-METADATA-C2-20261024.json) binds all37
current components and117 passing supervised numerical, contract, process and
preparation tests (zero failures/errors/skips). Actual small generated process
tests cover withheld/permuted labels,
selected1/10/100 access, global checks, mixed/corrupt records, proof/hash linkage,
resource failures and descendant/orphan rejection. Saved controls preserve all600
old diagnostics after six-leaf extension/removal and verify100 baseline candidate
hashes; measured coverage is400/200. No saved labels are read or old scores rerun.
The [C3 full generated checkpoint](COUPLED-TIME-METADATA-C3-20261024.md) now passes
construct100, independent verify100 and evaluate100/600 on clean pushed source
`6191bbdc3b8093dd4a3bc2000d302f7b8fcf2e70`. The
[new metadata preflight](COUPLED-TIME-RUNNER-V2-METADATA-PREFLIGHT.json) qualifies
all24 operational gates. Actual100 candidate bytes and all600 old diagnostic
values/types match the frozen R4; explicit support is400 complete +200 incomplete.
Independent closeout validates211 actual records and203 resource records, with
the original caps and exact runtime preserved. The [aggregate evidence](COUPLED-TIME-METADATA-C3-20261024.json)
records actual resources and identities. Scientific REJECTED at14/16 remains
unchanged; this is metadata qualification, not musical acceptance.
P0 now completes the [projection/consumer review and generated registration](CONTEXT-ANCHOR-PROJECTION-PROTOCOL.md).
The [machine contract](CONTEXT-ANCHOR-PROJECTION-PROTOCOL.json),
[record schema](CONTEXT-ANCHOR-PROJECTION-SCHEMA.json) and
[P0 receipt](CONTEXT-ANCHOR-PROJECTION-P0-20261024.json) select the projection axis,
keeping coupled candidates and old scorers fixed. Generic APTA and native
`GridSegment::beat_at` support a source-valid context anchor before applicability;
the frozen Python projector/history producer have stricter in-window contracts.
The new hypothesis preserves the mathematical origin, filters exact owned Q32
points, advances model ordinals and binds meter to an owned point from the same
raw bar witness. It does not join independent windows into product-ready coverage.
Nine registration tests and five existing native-coordinate Rust controls pass.
The fetched Ruzina consumer snapshot and unchanged libapta pin are explicitly
bound; consumer/provider/pin/checkout and all37 C3 code components are preserved.
P1 now implements the [pure generated context-anchor projector and independent
oracle](CONTEXT-ANCHOR-PROJECTION-P1-20261024.md). The
[P1 receipt](CONTEXT-ANCHOR-PROJECTION-P1-20261024.json) binds the new components:
14 P1 +9 P0 tests pass with zero failures/errors/skips;446 generated call outputs
match the independent rational/enumeration oracle exactly. All246 old accepted
synthetic grid intersections and119 owned-meter intersections are preserved.
Maximum observed process RSS is32540 KiB; supervised P1 wall time is2.030268s.
All14 document bindings,17 reviewed sources and37 C3 components remain unchanged.
No source events/scorers/constructor/native producer/consumer are modified;
independent window models establish no continuous product coverage.
P2 now passes the [generated native/wire and consumer-policy probes](CONTEXT-ANCHOR-PROJECTION-P2-20261024.md)
under its [separate registration](CONTEXT-ANCHOR-PROJECTION-P2-PROTOCOL.json).
The [P2 receipt](CONTEXT-ANCHOR-PROJECTION-P2-20261024.json) records28 passing
selected tests,84 C/Rust constructions,168 reader roundtrips,42 byte-identical
GGRD/REVN/MTRD comparisons and20 expected negative builder rejections. All46
source-exact consumer policy checks pass, preserving destination banks on
rejection/fallback. The consumer's partial/hybrid rejection remains explicit;
generic native representability is not product adoption. Final native suite
time is4.953909s and observed process RSS28612 KiB; compilation has separate caps.
Preparation failures and repairs are preserved in the receipt. Production code,
P1 projection/oracle, old evidence and actual consumer checkout/provider/pin
remain unchanged. No current firmware/pinned-library/P4 qualification is implied.
P3 now registers the [matched projection evaluation](CONTEXT-ANCHOR-MATCHED-EVALUATION-PROTOCOL.md)
and [machine contract](CONTEXT-ANCHOR-MATCHED-EVALUATION-PROTOCOL.json), with a
[closed ledger schema](CONTEXT-ANCHOR-MATCHED-EVALUATION-SCHEMA.json), three public
counter examples and [registration receipt](CONTEXT-ANCHOR-MATCHED-EVALUATION-P3-20261024.json).
Ten registration tests pass, including88 support/correctness/context truth states;
23 new bindings and all14/17/37 P0 document/reviewed-source/C3 bindings verify.
The four cells compare original/fixed-coupled events under legacy/context
projection. G/M/D support partitions and shared correctness stay separate;
new support is never a shared correctness fix, and empty rates remain null.
The future scope is fixed generated100/600 with400/200 reference support;
real401/199 is excluded, and the exact leaf/runtime closure still needs P5 binding.
No projector/scorer, saved case, label, runtime image or campaign is executed.
Old scientific REJECTED14/16 and P1/P2 code remain unchanged.
P4 now passes the [pure matched ledger/meter implementation](CONTEXT-ANCHOR-MATCHED-EVALUATION-P4-20261024.md)
with its [component-bound receipt](CONTEXT-ANCHOR-MATCHED-EVALUATION-P4-20261024.json).
All15 new +10 P3 tests pass:824 meter-oracle,810 cell-oracle,3498 ledger-oracle
comparisons and816 unchanged canonical-meter comparisons on public generated
inputs. The helper imports nothing and validates ownership, support/correctness
partitions, null denominators and source/group/cohort bounds. Raw actual
unknown-successor masks remain separate from nominal projection cells.
All405 within-arm pairs also preserve support and shared correctness.
Supervised P4 wall time is2.131179s and observed process RSS34728 KiB.
P3's23 bindings, all14/17/37 P0 bindings and P1/P2 components remain unchanged.
No saved C3 cases, runtime image, full evaluator, runner or campaign is opened.
P5 now passes the [generated runner and operational preflight](CONTEXT-ANCHOR-MATCHED-EVALUATION-P5-20261025.md).
The [component-bound preflight](CONTEXT-ANCHOR-MATCHED-EVALUATION-P5-PREFLIGHT.json)
and [aggregate evidence](CONTEXT-ANCHOR-MATCHED-EVALUATION-P5-20261025.json) record
14 new +15 unchanged P4 +10 unchanged P3 tests, zero failures/errors/skips.
Separate PROJECT/VERIFY/EVALUATE processes complete the public100/600 fixture:
1200 projections,2400 cells,7416 ledgers and103 canonical aggregate tables.
Phase times are6.889/8.828/19.332s; worker RSS/HWM is24040/24060/188172KiB.
Inputs plus attempt use24255410bytes, within unchanged limits. The independent
oracle precedes label loading; support gains cannot override shared breaks.
The metadata-only C3 audit rehashes3716 bound files without parsing reference,
event or score leaves. Derived runtime closure matches the unchanged C3 parent
bytes and binds actual loaded source/runtime before/after phases. All historical
authorities remain unchanged. P5 is public operational evidence only; the
subsequent fixed C3 comparison is recorded below. Real-runtime H0 remains unrun.
P6 now completes the [single fixed generated matched comparison](CONTEXT-ANCHOR-MATCHED-EVALUATION-P6-20261025.md)
on clean pushed source `2a5fa3a129fb55b5058adc8753fec2223ae76d0f`, after its
[separate registration](CONTEXT-ANCHOR-MATCHED-EVALUATION-P6-PROTOCOL.md).
All100/600 cases,1200 independently verified projections and2400 cells complete.
Operational integrity PASS; **PAIR_REJECTED_ON_GENERATED_DIAGNOSTICS** because
meter loses25 supported windows despite25 gains, and downbeat loses25 with no gains.
On390 shared complete grid windows, complete-sequence correctness333 ->339 gives
six fixes/zero breaks; joint stays347. Those fixes do not override support losses.
The [aggregate receipt](CONTEXT-ANCHOR-MATCHED-EVALUATION-P6-20261025.json) records
all comparisons/strata and7560 independently checked ledgers/1260 subtotals.
All3716 input bindings and414 attempt files remain unchanged. Phase times are
23.607/24.829/65.689s; worker RSS/HWM24060/24120/192312KiB; attempt19758218bytes.
No solver, candidate reconstruction, campaign retry or new real scoring ran.
P7 now closes the [read-only support diagnosis](METER-CONTEXT-P7-DIAGNOSIS-20261025.md):
each of25 affected sources moves one downbeat from window1 to window0. Owned
downbeats fall3 ->2 in complete window1 and rise2 ->3 in incomplete window0;
the frozen in-window two-bar rule explains every loss/gain. All305 read files and
414 attempt files verify; no projection/scoring runs. The refreshed
[P4 product budget audit](METER-CONTEXT-P4-BUDGET-20261025.md) binds current Ruzina
source d000572c; numeric whole-pipeline allocations/deadlines remain UNKNOWN.
MC-00 now registers the [bounded meter-context contract](METER-CONTEXT-PROTOCOL.md)
and [machine protocol](METER-CONTEXT-PROTOCOL.json) before implementation. It
preserves P1 grids and owned meters; fallback uses at most two preceding/following
downbeats, exact fit tolerance and owned publication. Conflicting meter/phase
hypotheses abstain. Gaps and real dispatch remain excluded.
MC-01 now passes the [pure meter-context prototype and public checks](METER-CONTEXT-MC01-20261025.md).
The [component receipt](METER-CONTEXT-MC01-20261025.json) records38 passing tests:
15 new,14 unchanged P1 and9 unchanged P0 registration, zero failures/errors/skips.
All826 independent full-record comparisons agree;501 new context meters and280
P1-owned meter tuples preserve exact grid ownership. Public one-frame crossing
examples retain meter for3/4 and4/4 in both directions; conflicting hypotheses
abstain. Suite1.889s, worker RSS/HWM26884KiB; parent/host-control costs are separate.
The initial missing-jsonschema old-control environment is retained separately;
all23 old controls pass using the existing host runtime, with no dependency change.
No saved C3 cases or scores enter MC-01; P6 remains rejected. Product budgets and
real-runtime H0 remain open.
MC-02 now registers the [operational adapter contract](METER-CONTEXT-MC02-PROTOCOL.md)
and [machine bindings](METER-CONTEXT-MC02-PROTOCOL.json), before implementation.
It reuses a private instance of the frozen phase engine, fixed MC-01 helper/oracle
facades, canonical scoring and public fixtures. New protocol/runtime identity and
semantic job-to-scope binding precede labels; old authorization cannot select it.
MC-02 now passes [generated operational qualification](METER-CONTEXT-MC02-20261025.md).
The [new preflight](METER-CONTEXT-MC02-PREFLIGHT.json) binds83 components and actual
loaded profiles; [aggregate evidence](METER-CONTEXT-MC02-20261025.json) records33
passing tests (18 process/15 MC-01 controls), zero failures/errors/skips. All100/600
public cases,1200 independently verified MC-01 projections and2400 cells complete.
Five inherited canonical helpers match qualified P5 profile bytes; every other
source/runtime file is bound with zero unknown dependencies. Verification loads
neither production projector. New identity and rehashed job/scope divergence tests
fail closed before labels. Independent closeout checks7416 ledgers/1236 subtotals
and415 unchanged attempt files. Phase15.281/17.359/29.019s; worker
RSS/HWM22844/22928/186856KiB; inputs plus attempt25047875bytes.
The read-only checker's initial component-subset assumption failure is retained;
the corrected checker verifies inherited profile bindings with no suite/scoring retry.
No saved C3 cases open at MC-02; old P6 stays rejected and real gates stay open.
MC-03 now registers [one fixed generated meter-context comparison](METER-CONTEXT-MC03-PROTOCOL.md)
and its [exact generated-scope identity](METER-CONTEXT-GENERATED-SCOPE.json),
binding all three protocols,83 components, the qualified runtime/preflight and
the fixed100/600 C3 closure to one fresh destination. No numerical code changes.
MC-03 now closes the [single fixed generated comparison](METER-CONTEXT-MC03-20261025.md)
on clean pushed source `ccb872183f507e7c3734b359b507faf37f816178`.
Operational integrity PASS; **PAIR_REJECTED_ON_GENERATED_DIAGNOSTICS** solely for
downbeat_support_loss. Meter support585/600 in both arms has zero losses. Complete
downbeat support is390/400 in both; incomplete downbeat148 ->123 causes25 losses.
Saved-record diagnosis places every loss in boundary/window0: original CONTEXT
publication is in reference span; the preserved candidate P1 point is before it.
Their model meter-phase class agrees, but missing reference support stays unknown.
All1200 projections independently replay;7560 ledgers/1260 subtotals and3716 input
bindings/415 unchanged attempt files verify. The [aggregate receipt](METER-CONTEXT-MC03-20261025.json)
preserves all comparison/stratum/resource evidence. Phase42.779/45.367/87.825s;
worker RSS/HWM22888/22920/192360KiB; attempt20458830bytes. No retry or code change.
MC-04 now closes the [publication/phase/reference contract review](METER-CONTEXT-MC04-CONTRACT-REVIEW-20261025.md)
with a [bound decision/proof record](METER-CONTEXT-MC04-CONTRACT-REVIEW-20261025.json).
MTRD binds one owned point; the current consumer derives phase modulo numerator.
Whole-bar witness shifts on the same valid grid preserve neutral phases but can
change the single published-point reference mask. Equal ordinal residue across
different grids does not prove physical phase equivalence. All83 component hashes
and415 MC-03 attempt files remain unchanged; no projection/scoring/build runs.
Decision: stop expanding MC-00 fallback and retain P3/MC-03 rejection/veto. Select
a separate public phase-equivalence evidence diagnostic alongside the unchanged
published-point channel, rather than moving a witness to rescue observed support.
MC-05 now verifies the [public fixed-grid phase-evidence companion](METER-PHASE-MC05-20261025.md)
under the [preimplementation contract](METER-PHASE-MC05-PROTOCOL.md) and
[registration](METER-PHASE-MC05-PROTOCOL.json). Pure reference-free extraction and
evaluation-only canonical per-point scoring preserve the original published M/D
channel. All16 public tests/234 full-record oracle comparisons and four unchanged
canonical controls pass; empty E stays UNKNOWN, and points/windows remain distinct.
Final suite0.512142s; self RSS21912KiB. No saved-cohort scoring or native activation.
The [bound receipt](METER-PHASE-MC05-20261025.json) records exact components/evidence.
MC-03 remains rejected; this is a host measurement diagnostic, not detector gain.
MC-06 now [registers the saved-generated interpretation audit](METER-PHASE-MC06-AUDIT-PROTOCOL.md)
with a [fixed scope and binding record](METER-PHASE-MC06-AUDIT-PROTOCOL.json).
Registration SHA-256:
`ce5ad4a39829d06ccfe89b52330c1baa2d0cc0b080b64f6ea3865af9b625ac44`.
All415 old attempt files,3716 C3 input bindings and83 historical components are
rehashed without parsing per-source labels/events/projections/scores. Exact old
manifest/completion roots, a new external inventory and fresh output root are bound.
M/D remain canonical; E gets separate window ledgers and point denominators.
The [registration checks](METER-PHASE-MC06-REGISTRATION-20261025.json) record
documentation/binding evidence only. No new code, suite, interpretation run or
scoring occurs. The historical runtime is a dependency; the new execution path
is **REGISTERED_REQUIRES_PUBLIC_PREFLIGHT**, with no launch authorization yet.
MC-07 now verifies the [saved-format adapter/public operational preflight](METER-PHASE-MC07-20261025.md)
and binds its entrypoint, source and loaded-runtime bytes in the
[readiness receipt](METER-PHASE-MC07-PREFLIGHT.json). All22 tests/211 phase-record
and1053 ledger-oracle comparisons pass, with four negative resource checks.
The new public100-source/600-window pipeline emits945 M/D/E ledgers and630 arm
subtotals; it opens no saved MC-03 cases. Both phases preserve canonical M/D,
freeze K before labels, use frozen runtime/source/input overlays and enforce a
hard256MiB worker AS limit in addition to existing deadlines/RSS/byte checks.
Phase86.802/236.593s; worker RSS/HWM77048/76892KiB. The initial negative-link
harness failure, successful19-test run and final hardening/22-test run are retained;
no MC-05, P3 or old-result bytes changed. MC-03 remains rejected.
MC-08 now completes [one saved-generated interpretation audit](METER-PHASE-MC08-20261025.md)
on clean pushed source`115ff67265973f1299e913bc93910ff8d7f7fc9f`, with
[aggregate evidence](METER-PHASE-MC08-20261025.json). All100 sources/600 windows,
1200 projections,945 ledgers and630 subtotals close without retry. Independent
checks cover1200 original cells,3881 point rows,630 old M/D ledgers,315 E ledgers,
315 transition tables and unchanged415 old/3716 input/210 new attempt files.
E supports583 windows in both arms, all supported phase points correct;17 windows
stay UNKNOWN. Original/coupled E-point denominators1891/1865 remain separate.
All25 old boundary/incomplete D losses have E support/correctness in both arms;
the old D counts538/513, veto and MC-03 rejection remain unchanged. No detector gain.
Phases51.065/62.185s; worker RSS77392/77536KiB. This closes the generated meter-
support investigation; no projection, model, real replay or native activation.
H0 now [registers a metadata-only historical real-runtime audit](REAL-RUNTIME-H0-PROTOCOL.md)
with [six pinned metadata roots and strict program-byte boundaries](REAL-RUNTIME-H0-PROTOCOL.json).
The four public boundary fixtures pass without historical contents. Independent
old hashes and as-of registration identities stay distinct; project/data bindings
are excluded from runtime reads, and missing loader coverage remains UNKNOWN.
H0 now completes the [historical real-runtime metadata audit](REAL-RUNTIME-H0-20261025.md)
with [aggregate proof](REAL-RUNTIME-H0-20261025.json), measured on clean pushed
source`43445ad7890da7b2deb48bfe5ef624364da77441`. All11362 selected program files
are stable across three passes:11361 equal, one changed`libz.so.1.3`. The bound
real DD-05 construction freeze records the old zlib hash; current bytes match the
subsequent generated environment. Original neural/dense freezes omit interpreter/
external-system identities, and9457 unrecorded filenames (9433 caches/24 shared
libraries) remain coverage candidates, not presumed new installs. Four of six
metadata roots have independent parent attestation; all six rehash unchanged.
Four public checks and independent closeout pass. No protected data, weights,
model import/inference/scoring or package mutation occurs. H0 becomes
**AUDITED_WITH_DRIFT_AND_COVERAGE_GAPS; real execution remains NOT_READY**.
H1-R now [registers immutable real-neural-runtime preparation](REAL-RUNTIME-H1-PROTOCOL.md)
with [fixed identities, synthetic checks and limits](REAL-RUNTIME-H1-PROTOCOL.json),
based on clean pushed source`c2941f1c6115ca31b57cc2c948324aea592e1b52`.
It preserves both original models and separates program/resource/weight membership,
cache and ELF closure, read-only execution and independent closeout. The existing
dense CLI's preflight-only path still binds real inputs, so H1 requires a separate
synthetic-only worker calling the unchanged canonical checks directly. Two fresh
workers must cover existing checks, fixed30-second chunk coverage and generated
PCM/resampling fixtures. This is registration only: no runtime copy, model import,
weight hash or inference has run; real execution stays **NOT_READY**.
Registration document checks verify17 authority/component identities, two selected
metadata digests, canonical constants/geometry, static call boundaries and local
links. These are document checks; H1-P negative tests and H1-Q remain NOT_RUN.
The historical next step was H1-P implementation followed by H1-Q qualification.
Both are now deferred by the product-first plan at the top of this document.
If PF-04 later selects H1, its full original requirements still apply; a different
runtime scope needs a separate registration and cannot claim H1 qualification.
No automatic real replay or product/native promotion follows a synthetic PASS.
The
[repair plan](COUPLED-TIME-R5-REPAIR-PLAN-20261024.md) and
[machine checklist](COUPLED-TIME-R5-REPAIR-PLAN-20261024.json) remain the frozen
pre-registration baseline. C0's machine stage.next=C1 is historical; this later
C1/C2/C3, P0 through P7, MC-00 through MC-08 and H0/H1 handoffs are historical;
the product-first plan at the top owns continuation. Full generated
C3 execution/parity and its metadata preflight remain preserved.
Real authorization remains absent. Real dispatch
also rejects shape-only future tokens pending registered scope-report content
checks. The generated projection axis is now registered by P0; a real-scope
projection decision remains unregistered. H0 metadata is now audited with drift
and coverage gaps; real execution remains NOT_READY.
Neither C0 nor C1 permits a threshold change, attempt replay or real run. Preserve the historical real runtime
freeze; this generated compatibility result does not requalify it.
The [registered R5 saved-generated audit preparation](COUPLED-TIME-R5-AUDIT-PREP-20261024.md)
now adds an output-only artifact inspector and nine passing generated tests. Its
[read-only scope](COUPLED-TIME-R5-AUDIT-PROTOCOL-20261024.json) permits paired-counter,
topology and label-blind projection diagnosis, with no candidate/scoring dispatch.
The exact R4 inputs/results,25 code bindings and13 immutable components stay frozen.
That preparation was committed/pushed before the clean-source audit described
above; the preparation-only NOT_RUN state is historical. Real authorization stays absent.
Preserve both failed attempts; do not resume them, score their subsets, raise
caps, retune or repair/replay within them. CT-05 stays closed. Any later real
attempt needs a separate registered scope, matching preflight and explicit
handling of historical runtime identities; generated runtime compatibility does
not requalify the old real neural freeze.
The numerical proposal and prior rejection remain frozen; no new inference ran.
Independent transfer, confidence, whole-pipeline resources, native consumer,
physical P4, fresh acceptance and release stay open. No production promotion follows.
Commit/push each verified checkpoint before the next.

The plan separates raw-event, unchanged OLS-projection and actual-interval
evaluation. A failed development gate stops transfer and native implementation;
independent transfer and whole-pipeline P4 feasibility must precede a large
Rust port. Product budgets and future representation/inference decisions may
not be invented by the implementing agent. Historical results below stay frozen.

## Historical continuation — resume after 2026-10-22

Continuation update: the [PCM lattice experiment](S6-LATTICE-METER-EXPERIMENT.md)
now implements same-grid attack measurement and independent provisional
publication. Its three generated end-to-end musical probes fail; the path is
diagnostic-only. Upstream S6 tempo-family/phase selection is the next algorithm
target. The completion criterion below remains open; passing coordinate tests
or tempo-only consumer conversion cannot close it.

Subsequent selection work adds the separately opt-in
[sparse-attack candidate](S6-ATTACK-GRID-EXPERIMENT.md). It fixes the three
generated reproductions and improves the frozen synthetic challenge from 2/36
to 36/36 complete grid/meter/downbeat cases, with no broken baseline-correct
case. This is diagnostic transfer only; independent recorded music, stable
publication/product adoption and P4 acceptance remain open.

The [recorded development probe](S6-RECORDED-DEVELOPMENT.md)
rejects sparse-attack promotion: 0/360 supported windows on 60 already-spent
recorded prefixes, versus original support in 360/360. Correctness is unmeasured
without verified frame labels. Next work is a new onset-evidence front end for
continuous music, not threshold tuning of this rejected sparse candidate.

The separately opt-in
[energy-novelty front end](S6-NOVELTY-EXPERIMENT.md) finds enough separate events
in all 360 recorded windows. All still fail the unchanged irregular-lattice
vetoes, so supported grids remain 0/360 and promotion is rejected. The 120 old
coarse/sparse outputs remain byte-identical. Resume with independently labeled
open-development beat coordinates and a pre-registered selector that separates
musical beats from other onsets; do not tune the spent recordings' thresholds.

The [event-lattice oracle](S6-EVENT-LATTICE-EXPERIMENT.md)
recovers the exact previously verified 60-row labels and measures actual window
correctness. Coarse S6 has 95/360 correct period/all-beat-phase windows; the new
host-only event selector has 16/360, with six fixes and 85 breaks. Its frozen
gate rejects native implementation. All 180 retained native files are identical.
Resume with external labeled development inputs and explicit phase/tempo-family
ambiguity; the recovered DJ set remains spent and formal holdouts remain closed.

Latest continuation: the [ASAP native baseline](ASAP-NATIVE-DEVELOPMENT.md)
prepares only the previously defined 40 development performances, with no
holdout MIDI/audio fetched or rendered. The unchanged native binary completes
all 240 source windows. Coarse S6 confirms joint period/all-beat phase in 1/160
reference-complete windows; sparse/novelty emit no grid. This rendered-piano
stress result is a development baseline, not a new selector or acceptance.
This is followed by the recorded-music baseline below.

Latest continuation: the [Ballroom native baseline](BALLROOM-NATIVE-DEVELOPMENT.md)
prepares exactly forty frozen development recordings, with no holdout WAV
extracted, decoded or analyzed (the compressed archive contains holdout bytes).
The identical native binary completes 240 windows, 165 with complete reference
context. Coarse S6 confirms joint period/all-beat phase in 9/165; sparse/novelty
emit no grid. Four high-confidence grids are wrong and six have unknown context.
Both external baselines now exist. The next experiment is registered below;
keep formal holdouts and fresh acceptance inputs closed.

Latest checkpoint: the [dense temporal protocol](S6-TEMPORAL-MODEL-EXPERIMENT.md)
and [machine-readable parameters](S6-TEMPORAL-MODEL-PROTOCOL.json) now freeze a
label-blind renewal-path probe using all native energy-novelty bins, variable
inter-beat intervals and competing phases. Historical failed continuity models
and the event oracle remain closed. No detector code or scoring changes at
registration. Stage A is completed below; no candidate corpus scoring yet.

Latest continuation: [dense native capture](S6-DENSE-TRACE-CHECKPOINT.md) adds
the separate `experimental-s6-temporal-trace` / `temporal-trace-diagnostics`
options. All 240 ordinary files across eighty development sources remain
byte-identical; 480 complete dense windows retain 449991 bins, including weak
values absent from peak traces. No selector or scorer changes. Verification
passes 289 default / 328 all-feature tests per debug/release and 66 focused
sanitizer tests. Stage B is implemented below; no candidate corpus scoring yet.

Latest checkpoint: the [stage B host model](S6-TEMPORAL-HOST-CHECKPOINT.md)
implements the frozen two-path/128-tempo recurrence, exact source-coordinate
fitting and competing-phase comparison. Thirteen new synthetic tests and 23
existing protocol/scorer checks pass; native processing/binary hashes remain
unchanged. A full-size weak-pulse fixture exposes a double-tempo boundary alias,
retained without changing the model. Stage C is completed below.

Latest continuation: the [ordered temporal development gate](S6-TEMPORAL-DEVELOPMENT.md)
evaluates all forty registered ASAP sources / 240 windows with the unchanged
model and scorer. Joint-correct windows improve 1 → 4 and period-correct 1 → 6,
but two previously phase-correct windows break. The frozen zero-phase-break
veto **rejects the candidate and stops before Ballroom**. Forty-six Python
tests and post-run rescoring/hash checks pass; native processing is unchanged.
The preceding checkpoint is pushed as
`b32345f77660c3f4864b188e941bc9d31886aa68`; this continuation is committed and
pushed separately before the next step, with historical evidence hashes intact.
**Current next: separately register a bounded label-blind dense beat/downbeat
decoder for variable timing and competing phase/family paths.**
The [complete capture](NEURAL-DENSE-RESULT-20261023.md), measured at clean pushed
`297284933e922a669f65b8939b824da7b9e6f740`, retains 150095 two-channel f32 rows
over all 100 sources/600 windows. Original inference, saved legacy records and
decoded postprocessing reproduce all 6095 beat and 1851 downbeat events exactly,
plus the separate 10/3 exclusive-endpoint events. All rows, including 98 centered
at source end and nonpositive/weak evidence, are retained and covered.
Independent binary/center/window/chunk/event replay passes without another real
model forward. No labels or musical scoring are read. Bind this completed trace
set before defining a bounded decoder and zero-regression controls; do not
retrain/change model, tune the failed piecewise fit or reopen reference research.
The [capture experiment](NEURAL-DENSE-CAPTURE.md) and
[fixed protocol](NEURAL-DENSE-CAPTURE-PROTOCOL.json) freeze unchanged upstream
forward/postprocessing, full f32 row retention, source/S6/boundary mapping,
coverage proof and exact saved-event replay before any real inference.
The [preflight](NEURAL-DENSE-PREFLIGHT.md) passes 148 Python tests, 37 unchanged
Rust controls per debug/release profile and two actual pinned-runtime synthetic
dense captures with bit/exact-event/coverage checks. Registration and preflight
were committed/pushed before the single real pass; commit/push the result before
decoder registration. No labels, musical scoring or new decoder in this capture.
The [learned-piecewise result](LEARNED-PIECEWISE-RESULT-20261023.md) rejects the
fixed candidate at clean pushed `7c6faac44a46a33e0146d0eae57993e6258f802e`:
174/401 nominal joint windows versus 187 OLS, zero fixes and 13 breaks; actual
complete sequences 95 versus 97 under matched actual-successor diagnostics.
All nine gates fail, including meter/downbeat no-regression. Five joint breaks
remain accepted but wrong, so guard removal/capacity increases are not a full
repair. All 100 label-isolated candidates, independent fits/partitions and 600
scores reproduce. No transfer or same-cohort rescue follows this rejection.
The local bound upstream source exposes `Audio2Frames` logits before
`Audio2Beats` postprocessing. Its separately registered complete capture above
preserves model/preprocessing/coordinate/cap contracts and saved-event parity,
without scoring labels. This supplies trace integrity for a future separate
bounded probability decoder addressing competing timing/family/phase paths.
The [learned-event experiment](LEARNED-PIECEWISE-EXPERIMENT.md) and
[fixed protocol](LEARNED-PIECEWISE-PROTOCOL.json) register adaptive pieces,
one-hop learned residuals, actual seam checks, eight-piece source cap and
zero-regression gates. Construction is isolated from reference labels and all
100 candidate outputs are frozen before labels are loaded for scoring.
The [implementation/preflight](LEARNED-PIECEWISE-PREFLIGHT.md) passes 130 Python
tests, 37 unchanged Rust controls per debug/release profile and strict checks.
Registration and preflight were committed/pushed before the one 100-source
run; commit/push its rejected result before the dense-logit registration.
The [terminal quantized result](QUANTIZED-GUIDED-RESULT-20261022.md), measured at
clean pushed `77c7be4ed8847859d746a4d6d02e5cb0c54d6556`, adds 13 wire-qualified
reference paths: 60/100 total with 166 same-grid meter records. Three further
native graphs require 11/13/13 pieces and fail wire/builder capacity; twelve
continuous-feasible sources have no path in the fixed guided family and 25
retain exact earlier relaxation contradictions. All 47 legacy responses remain
identical. Independent affine intersections/forward minima, native/meter replay
and all 600 old/new scores reproduce. The 240/401 wire joint result is
label-based representation feasibility; actual model OLS remains 187/401.
Reference-construction research is closed. Construction for the next experiment
must use learned events/windows/availability only, with labels isolated in
scoring; preserve the original regressions and frozen failed candidates.
No new reference-anchor search or segment-cap change follows. Listening-based
attribution of annotation/timing variation, independent transfer, fresh acceptance,
confidence, product/P4 qualification remain separate open work.
The [terminal experiment](QUANTIZED-GUIDED-EXPERIMENT.md) and
[fixed protocol](QUANTIZED-GUIDED-PROTOCOL.json) register one deterministic
integer-anchor family, unchanged eight-segment cap, explicit prior controls and
a mechanical audit of the 25 contradictions. No additional reference optimizer
follows this study, regardless of its result.
The [preflight](QUANTIZED-GUIDED-PREFLIGHT.md) passes 112 Python tests, 37
focused Rust tests per debug/release profile, strict checks and three generated
legacy/guided interop fixtures. Registration and preflight were committed/pushed
before the single run; commit/push its result before learned-event registration.
The [free-phase result](FREE-PHASE-RESULT-20261022.md), measured at clean pushed
`5ca4420ae2f46194904395b9e33164c80d63921b`, finds 75/100 complete continuous
paths: all 47 prior native witnesses plus 28 of the previously unsupported 53.
The other 25 remain infeasible under the registered necessary relaxation;
two contain empty individual domains and 23 have accumulated interval
contradictions. All 100 solver/checker/reverse-chain verdicts and all 600 old/new
scores reproduce. The 300/401 joint window result is label-based feasibility,
not detector accuracy or native serialization. Its additional paths are tested
by the terminal quantized study above, preserving all 100 sources, the 47
previous controls and the 25 explicit contradictions.
The [free-phase experiment](FREE-PHASE-REACHABILITY.md) and
[fixed protocol](FREE-PHASE-REACHABILITY-PROTOCOL.json) are registered before
implementation. Exact continuous intervals and an independent strict
difference-constraint checker must agree; all prior native witnesses and old
scores must remain admissible/unchanged. This does not construct a native grid.
The [host preflight](FREE-PHASE-PREFLIGHT.md) passes 100 Python tests and 33
unchanged native control tests per debug/release profile, plus format/Clippy/
no-default checks. Registration and preflight were committed/pushed before the
one fixed-cohort run; commit/push its completed result before the next study.
The [segmented reference result](SEGMENTED-REFERENCE-RESULT-20261022.md) finds
47/100 complete anchored-family paths; all 47 pass native/wire/builder checks
with 1..7 segments and 135 same-grid meter records. On that same 47-source
subset, constant reference OLS has 161/188 joint windows and segmented actual
successors have 188/188. This is label-based representation feasibility.
The other 53 have no path in the fixed anchored family, rather than an observed
eight-segment rejection. That fixed-family result is preserved; the separate
free-phase study above now distinguishes its necessary timing incompatibilities
from fixed-anchor restrictions, before any new native fit or capacity change.
The [measured timing audit](TIMING-FAILURE-AUDIT-RESULT-20261022.md) confirms
106/401 windows with no constant period within every reference beat's +/-1%
interval; complete reference-event OLS passes 227/401, versus model 187/401.
This witness is not an accuracy ceiling: eleven windows pass only with the
model. Model failures also contain 123 raw-correspondence mismatch flags and
35 non-unit period families, overlapping reference variation. Test reference
segments solely as representation witnesses, preserving source ordinals,
same-grid meter, coverage and the eight-segment cap; then separately address
learned variable timing and family ambiguity. No new detector is promoted.
The [segmented-reference feasibility](SEGMENTED-REFERENCE-FEASIBILITY.md) and
[protocol](SEGMENTED-REFERENCE-FEASIBILITY-PROTOCOL.json) registered a fixed
anchored-piece family, exact Q32 constraint intervals, minimum-count partition,
junction checks and actual native/wire/meter validation before implementation.
Registration and preflight were committed/pushed before the single witness run
at clean `42c9827d91c1f86203193d4d8b3acef0327a359d`; all 100 plans/minima,
47 Rust graphs and 600 scores independently reproduce.
The [host implementation and preflight](SEGMENTED-REFERENCE-PREFLIGHT.md) now
passes 76 Python tests, 33 focused Rust tests per debug/release profile, strict
format/Clippy/no-default checks and three generated Python/Rust/MTRD fixtures.
The completed result is pushed at `5ba4001`, before free-phase registration. No
segmented detector accuracy, product-owner or physical qualification is claimed.
The [read-only audit](TIMING-FAILURE-AUDIT.md) and
[fixed protocol](TIMING-FAILURE-AUDIT-PROTOCOL.json) registered reference-period
compatibility, fixed tempo ratios, raw-event correspondence and exclusive triage
with overlapping flags before implementation and saved-data diagnostics.
Registration and preflight were committed/pushed before the run at exact clean
`6f480bce5df180261f0b01ac3200f131dae3ab7d`. All 600 diagnostics and original
scores independently reproduce; both original coarse-to-OLS regressions remain.
Its [host implementation/preflight](TIMING-FAILURE-AUDIT-PREFLIGHT.md) now passes
17 new and 44 unchanged Python tests, including exact interval boundaries,
tempo-family/phase errors and the limits of reference-only constant fits.
Commit/push this completed read-only audit before the next registration. No
new estimator, audio/inference, transfer or product qualification is claimed.
The [PCM-anchor result](PCM-ANCHOR-TIMING-RESULT-20261022.md) rejects the fixed
local-rise refiner: 186/401 joint-correct windows versus OLS 187/401, with two
fixes and three breaks, plus one new coarse joint regression. Only 797/6095
anchors have supported rises; 774 move. All 100 source PCM refinements / 600 scores
independently reproduce. The reserved ASAP transfer is stopped before audio,
labels or inference; no same-cohort radius/contrast/dominance rescue follows.
The
[four-neighbor reconstruction result](MULTIBEAT-TIMING-RESULT-20261022.md)
rejects that exact candidate: joint correctness is 188/401 versus OLS 187/401,
with thirteen fixes but twelve breaks, plus 28 phase, sixteen meter and twelve
downbeat breaks. Six joint breaks occur despite an accepted candidate fit;
both original regressions remain. Do not widen the fit, relax guards, add a
fallback or port this rejected candidate. That result selected finer PCM timing
around fixed musical anchors as a separately registered evidence axis.
That hypothesis is now completed and rejected above.
The
[PCM-anchor experiment](PCM-ANCHOR-TIMING-EXPERIMENT.md) and
[protocol](PCM-ANCHOR-TIMING-PROTOCOL.json) registered this single local
energy-rise hypothesis, fixed original OLS control, unchanged-anchor ambiguity
policy and conditional forty-source ASAP transfer before implementation.
Registration and preflight were committed/pushed before GTZAN scoring at clean
`f09263db482268839b2f69fb4309fe7664e4207f`; its development veto stops transfer. Its
[host implementation/preflight](PCM-ANCHOR-TIMING-PREFLIGHT.md) now passes
21 new synthetic tests and 44 unchanged reference/scorer tests. Native code,
default CI dependencies and production behavior remain unchanged. Preserve this
measured rejection and all earlier failed baselines before the diagnostic audit.
The completed
[representation audit](EVENT-REPRESENTATION-RESULT-20261022.md) preserves all
6095 events in explicit wire payloads, but raw adjacent intervals yield only
10/401 joint-correct windows versus OLS 187/401; both original regressions remain.
Exact segments exceed the eight-segment wire cap on 98/100 sources, and no raw
explicit or segmented complete graph passes existing native validation. All
events lie on a 20 ms lattice; the audit selected the subsequently rejected
multi-beat reconstruction before another model/backend port or consumer change.
Keep the scorer, validators, wire limits and failed baselines unchanged.
The [multi-beat experiment](MULTIBEAT-TIMING-EXPERIMENT.md) and
[fixed protocol](MULTIBEAT-TIMING-PROTOCOL.json) registered one host-only
four-neighbor OLS extension, nine-event minimum support, fixed residual/count
guards and zero-break vetoes before implementation or candidate scoring.
Registration and preflight were committed/pushed separately before the single
saved-event run at clean `7503e837af2457eaa8730d1ddac2e6377db28fc6`.
Its failed veto ends this candidate without a same-cohort rescue.
The [host implementation and preflight](MULTIBEAT-TIMING-PREFLIGHT.md) now pass
18 new synthetic tests and 26 unchanged reference/representation/scorer tests.
All 100 source records / 600 windows now independently reproduce; the frozen
scorer and prior inputs are byte-identical. Native candidate graph construction
is stopped by the musical veto. Physical P4 and production gates remain open.
Beat This! passes all four event/continuity screening gates on the
100-source benchmark; original BeatNet fails all four, rejecting its port.
Beat This! projection improves joint correctness 47 -> 187/401 complete-context
windows but breaks two previously joint-correct cases. Preserve the scorer and
all regression cases; neither model is production/P4-qualified. Confidence and
cross-dataset identity verification remain open. BeatNet+ licensing is unresolved.
The [representation experiment](EVENT-REPRESENTATION-EXPERIMENT.md) and its
[host implementation/preflight](EVENT-REPRESENTATION-PREFLIGHT.md) preceded the
completed saved-event run at clean source
`5a78304693d84b0914b4142b6a5dda2689f7ae3b`. All 100 sources / 600 windows are
independently rescored, with byte-identical old inputs and no new inference or
corpus. Focused verification passes 26 Python tests, 30 Rust tests per
debug/release and eight actual-consumer synthetic cases. These checks establish
representation/policy behavior; they do not qualify a product detector.
The [reference experiment](NEURAL-REFERENCE-EXPERIMENT.md) and its
[fixed protocol](NEURAL-REFERENCE-PROTOCOL.json) now register the two checkpoints,
100-source GTZAN selection, event/continuity screening gates, projection and
representation audit before new annotation values or predictions are inspected.
Next: tested host adapters, hash-bound acquisition and synthetic parity, then
the single registered comparison if preflight succeeds.
The [host preflight checkpoint](NEURAL-REFERENCE-PREFLIGHT.md) adds tested
projection/preparation/adapters and a label-derived representation audit:
reference fits pass 6/160 ASAP and 49/165 Ballroom complete-context windows.
These are diagnostic witnesses, not detector accuracy or an impossibility
ceiling. GTZAN's first preparation stops for one missing annotation before
music inference; preserve it and register the metadata-availability repair.
The [availability amendment](NEURAL-REFERENCE-AVAILABILITY-AMENDMENT.json)
is registered and pushed before music inference. It filters annotation-file
presence before the unchanged balanced selection. The second preparation now
contains 100 verified/canonicalized sources; host synthetic network/decoder
parity and source-coordinate tests pass. Next: freeze source/runtime/weights,
run both fixed references once and rescore saved outputs.
This is now completed at exact clean source
`f00d482f775c51621ca03136d6e4941232cf24f4`; both models process all 100 sources.
Saved events and all 600 windows per output are independently rescored with
bound code/runtime/data hashes. See the measured result for the decision above.
Preserve this failed candidate; no threshold rescue or native temporal selector.

Continue on `rust-rewrite` with one end-to-end development slice:
**actual PCM -> grid and meter on the same lattice -> immutable published result
-> native Pajoniiir consumer validation**. Keep the new path behind
`experimental-s6-history` until independent evidence supports promotion.

1. Inspect the existing local-meter evidence and history-grid selection, then
   pre-register the bounded hypothesis, baseline, resource budget and veto before
   changing the estimator. Produce meter/downbeat evidence against the selected
   grid's exact coordinates; mechanical relabeling is insufficient. Retain the
   current mismatched local-meter rejection as a regression.
2. Publish a coherent caller-owned result with explicit source identity,
   generation/revision, supported ranges, unresolved gaps and capacity status.
   Verify retained copies across updates, cancellation and source replacement.
3. Exercise that result through the actual native consumer validator and owner
   boundary, including generation replacement and transactional rejection. Locate
   and verify the current consumer checkout/pin before changing integration code.
   Preserve the existing eight-segment wire limit and production defaults.

The slice is complete when a reproducible PCM fixture produces grid and meter
from the same evidence path, an immutable publication survives writer/source
replacement, and the actual consumer accepts a supported case while rejecting
unsupported, stale and exhausted cases without partial adoption. Record exact
source hashes, commands, allocation/capacity measurements and changed verdicts.
Synthetic matching labels alone do not satisfy this criterion.

After this software slice, independently verified musical development/acceptance
and physical ESP32-P4 timing, memory and audio-coexistence qualification remain.
The planning estimate is roughly 5–10 focused sessions for software completion,
with substantial uncertainty in meter/downbeat alignment; production readiness
is expected to take weeks and depends on those separate gates. This is an
estimate, not a committed schedule or evidence of completion.

### Saved checkpoint at commit `1876eb3`

The frozen-S6 correction, opt-in append-only history, provisional conversion and
mechanical meter binding below are implemented. The real local-meter fixture
still rejects; stable publication and consumer adoption are not implemented by
these additions. Latest host verification: 289 default / 308 all-feature tests
in each debug/release profile, 46 focused sanitizer tests, Clippy, no-default
compilation and zero-allocation instrumentation. The full C/oracle/CLI matrix
belongs to the earlier conversion checkpoint and was not rerun for binding.
See [the history record](S6-HISTORY-EXPERIMENT.md) and
[the current PCM experiment](S6-LATTICE-METER-EXPERIMENT.md) for evidence locations and
limits. Resume with item 1 above; do not repeat completed API-only slices.

## Authority and baseline

The chosen starting point is `1.1.0`, on the separate `rust-rewrite` branch.
Initial local and remote verification on 2026-10-03 found both at
`e0369e2ce4f0bf44c0b9c14c9ef32f97012d2785`, with a clean tree. This is a dated
baseline, not a promise about current refs. No wholesale later-branch merge.

Contracts: [CONTRIBUTING](../../CONTRIBUTING.md), [specification](../../specification/APTA-SPEC.md),
[API/ABI](../api/APTA-API-ABI-1.0.md), [1.1 API](../api/APTA-API-1.1-DEVELOPMENT.md),
[registry](../../specification/container-v1-registry.md),
[DJ sections](../../specification/APTA-1.1-DJ-SECTIONS.md), and
[development status](../status/APTA-1.1-DEVELOPMENT-STATUS.md).
The required upstream issue is [drafted locally](ISSUE-DRAFT.md); scope and
release compatibility have not been approved by the maintainer.

## Architecture and constraints

One workspace with an experimental portable `libapta` crate under `rust/` and
a separate safe desktop `libapta-runtime` synchronization boundary under
`rust/runtime/`. Its version
`0.1.0` describes the unpublished Rust crate only; C package/API/specification
versions remain unchanged. Core is `no_std`, forbids unsafe code, and uses no
allocator. `libm` supplies portable floating point square root/floor needed for
reference quantization. Desktop examples may use `std` and allocate explicitly.

Shared types in `rust/src/types.rs` use fixed-width values, checked lengths and
an explicit `Error` enum. These are native Rust types, not C ABI structures.
Serialization writes individual little-endian fields and never casts structs.
Session storage and output belong to the caller. Processing has a frame budget
and steps of at most 256 frames; zero budget fields mean unlimited, as in C.
A borrowed result view prevents concurrent mutation; copying to separate caller
storage allows a retained snapshot to outlive its session. The full C generation
pool, context lifetime and reference counting contracts still need adapters.

No filesystem, codec, thread or clock ownership enters the portable core.
Existing C consumers must eventually retain exported symbol names, calling
conventions, layouts, `struct_size`/`api_version`, error/status semantics,
custom allocators, push partial acceptance, pull exactly-once release, thread
contract, and immutable result acquire/release. Implement that boundary in a
separate narrowly audited FFI module only when a real slice can satisfy it.
Do not expose a partial library under the existing `libapta` shared-library ABI.

Container version 1 stays unchanged. Unknown optional sections are skippable;
unknown required sections fail. Known sections require payload semantics and
cross-feature validation before a full result is accepted. Borrowed envelope
inspection is deliberately distinct from full result validation. Buffer and
callback writers must eventually remain byte-identical. Preserve explicit
input, section, count, scratch and allocation limits.

ESP32-P4 requires fixed storage, bounded publication and no hidden heap use in
processing. Preserve fast/internal, PSRAM and DMA allocation-class distinctions
at the platform boundary. Existing C 30-minute capacity estimates and firmware
builds are not Rust measurements. Diagnostic physical boot is not qualification:
real USB/audio coexistence, 1,800-second timing/memory counters, thermals and
exact-candidate rerun remain open. No hardware operation is authorized here.

## Evidence and known failures

The initial C Release build (examples and warnings-as-errors enabled) passed
120/120 tests; explicit `APTA_BUILD_TESTS=ON` / reconfiguration enabled all
123/123, including installed conformance, versioned interchange and test
classification. The existing version-check include precedes the tests option,
so the first implicit-default configuration misses those three checks. The
Rust runner sets the option explicitly; no C build-source change is included. It includes API/layout/package checks, compatibility consumers,
container/streaming/builder tests, scheduler/ownership checks and synthetic DSP
coverage. Logs/builds live outside source at
`/home/shome/.local/share/libapta-audio/rust-rewrite/`.
The contribution guide's Clang sanitizer/fuzz configuration could not start:
Clang is not installed. GCC ASan/UBSan passed 116/116 after explicit test enablement; it does not
replace a libFuzzer campaign. The existing workflow pin audit fails on five
unpinned action references in `dj-candidate-comparison-1.1.yml`,
`key-validation-1.1.yml` and `meter-validation-1.1.yml`. Those unchanged files
are pre-existing failures; the Rust CI step introduces no new external action.

Software correctness and algorithm acceptance are different gates. The
[final DJ record](../status/APTA-1.1-FINAL-DJ-CORPUS-STATUS.md) retains a rejected
60-track attempt: key 15/60, downbeat 5/60, grid 4/60; meter 58/60. Key/grid
high-confidence errors fail. These are historical results, not rerun here.
Porting Rust does not fix them. Reproduce each affected failure before proposing
an improvement, preserve original gates and provenance, and reserve fresh
holdouts until the preregistered development gates pass.

Inspected later development ref `origin/agent/dsp-takeover-20260904` at
`b899eed4110d46ac4cf07eb0c924173ec0e7a59f`. Relative source changes concern
opt-in key mean normalization, contrast tracing and resonator workspace reuse
(`3fc7421`, `1e3a151`, `a883dd6`); no later core/port/container changes were found.
Its offline N1 solver repair and A1 attribution experiments are synthetic
research evidence, not production promotion. Historical E2 and fresh A1 banks
are spent. Inspect their source/protocols before touching key/NNLS; do not relabel
those results as fresh Rust evidence. Preserve accepted tempo ensemble and
confidence calibration IDs and gates during behavior-preserving ports.

Known waveform limitation retained for C comparison: clipping is derived from
the mixed signal, so opposing clipped stereo channels lose clipping provenance.
Rust rejects nonfinite F32 input before mutation, an explicit option in the
[PCM contract](../../specification/pcm-input.md); C replaces it with zero.
Neither choice is an accuracy improvement claim.

## Dependency order and acceptance

1. **Foundation and waveform interchange:** native types, checked container
   framing, WOVR semantics, PCM arithmetic, bounded sequential session. Require
   exact quantized C comparison, golden bytes, malformed input/resource tests,
   and PCM-to-container-to-C acceptance.
2. **Complete result model and container:** META, WDTL, TEMP/LGRD, GGRD/REVN,
   MKEY/MTRD/CONF in that dependency order; validated external-result builder,
   selective parsing and callback I/O. Require existing positive/negative
   fixtures, cross-feature checks, frozen 1.0 reader and deterministic bytes.
3. **Full session:** sparse ranges, overlaps, priority/FIFO/deadlines/aging,
   cancellation, pull/release, resumption/seeding, workspace planning and bounded
   immutable generation slots. Require no-allocation and concurrency/lifetime
   tests plus existing scheduler conformance.
4. **DSP parity:** three-band overview/detail, onset/S4 tempo/local grid, S6
   global/dynamic grids/revisions, key/meter and calibrated confidence. Define
   tolerances before comparison; waveform integer outputs and container bytes
   are exact. For later float DSP compare intermediate values with explicitly
   justified absolute/relative tolerances plus unchanged discrete selections.
5. **Native consumers first; legacy compatibility separately:** direct Cargo
   dependency on the portable core for native Rust consumers. Pajoniiir's native
   P4 architecture does not require ESP-IDF, C allocators, C ABI or C packaging.
   Keep product adaptation in the consumer. Verify its actual target/toolchain,
   storage and bounded work; host/no_std compilation is not embedded execution.
   C ABI, CMake/pkg-config, static/shared distribution, frozen C consumers,
   LP64/ILP32 layouts and ESP-IDF for actual IDF consumers remain separate gates.
6. **Separate algorithm improvements and release qualification:** reproduce
   failures, preregister changes, development/holdout separation, all original
   acceptance gates, physical P4 measurements, maintainer decisions and freeze.
   Retire C only after the agreed full replacement matrix passes.

Historical parallel ownership for initial implementation (current continuation uses one implementation agent): lead owns Cargo/root builds,
shared types/public root, integration example/tests and this document; container
agent owns `rust/src/container.rs` and container tests; DSP agent owns
`rust/src/waveform.rs` and waveform oracle/tests; runtime agent owns
`rust/src/session.rs` and session tests. Lead also owns the borrowed WAV decoder,
example, pipeline test and `rust/check.py`. Subsequent ownership transfers must be
explicit. Integrate before independent review; never reset another agent's work.

## Capability checklist

| Existing capability / source | Rust destination | Validation / status |
|---|---|---|
| Fixed-width results/errors, `include/apta` | [types.rs](../../rust/src/types.rs) | Native wire and in-memory result graphs implemented; C layout/status boundary pending |
| Header/directory/CRC, `src/serialization` | [container.rs](../../rust/src/container.rs) | Implemented; 16 container checks + strict C oracle |
| WOVR reader/writer | [container.rs](../../rust/src/container.rs) | Implemented; exact C golden roundtrip, malformed inputs, strict C reader |
| META and fingerprints | [meta.rs](../../rust/src/meta.rs), types/container | Deterministic bounded CBOR, recognized-field ownership and writer complete; source identity transport and opt-in CLI source-object SHA-256 implemented; host-supplied identity remains unverified |
| WDTL/detail interchange | [detail.rs](../../rust/src/detail.rs), container/types | Level-1 payload reader/writer and aggregate result validation implemented; exact C bytes; native eager sequential/sparse detail and sparse request protection/replay integrated |
| TEMP/LGRD, GGRD/REVN | [tempo.rs](../../rust/src/tempo.rs), [grid.rs](../../rust/src/grid.rs), [result.rs](../../rust/src/result.rs) | Payloads, canonical writing and cross-feature links implemented; exact C roundtrips; native default S4/S6 analysis and explicit revision acceptance integrated; explicit requested-capability path and 91 lifecycle profiles plus four expanded retry traces pass; full mask/failure matrix remains |
| MKEY/MTRD/CONF + cross-feature checks | [dj.rs](../../rust/src/dj.rs), result/builder | Payloads, limits, grid/quality links and canonical bytes implemented; default native key/meter/calibration integrated; accuracy gates unchanged |
| Buffer/stream/selective parse APIs | container/result/[stream.rs](../../rust/src/stream.rs)/[stream_write.rs](../../rust/src/stream_write.rs) | Complete known wire section set, bounded callbacks and selective retention; differences documented below; C ABI pending |
| S16/S24/S32/F32 interleaved/planar PCM | waveform/session | All five formats through typed views/session; exact C comparisons; C block ABI pending |
| Quantized mono/stereo overview | waveform | Implemented; 44 exact C oracle cases, ties, overflow, endpoint clipping |
| Three-band overview/detail | [band.rs](../../rust/src/band.rs), session/sparse | Three-band overview integrated; exact C comparisons; three-band detail remains outside original scope |
| Push/backpressure/EOF/budgets/cancel | session | Implemented sequential known/unknown duration; caller capacity plus safe std unknown-duration output growth; budget/backpressure/EOF/cancel tests pass |
| Pull/seek/release callbacks | [pull.rs](../../rust/src/pull.rs), [sparse_pull.rs](../../rust/src/sparse_pull.rs) | Sequential known/unknown and scheduled known-duration pull; exactly-once release and absolute-offset seeking; C callback ABI remains pending |
| Focus/requests/sparse ranges/scheduler | [sparse.rs](../../rust/src/sparse.rs), [scheduler.rs](../../rust/src/scheduler.rs), publication | Known-duration sparse overview/detail request policy, protection and replay integrated; oracle/review/combined acceptance below; musical focus/demand and S4 work/progress mapping integrated; twelve musical C scenarios pass |
| Context/static workspace/allocation classes | future runtime/FFI | Aggregate typed planning/atomic attachment and native std context quotas/lifetime; C layout/classes/custom callbacks pending |
| Immutable generations/pool/concurrency | session + [runtime](../../rust/runtime/src/lib.rs)/future FFI | Owned graphs, two core slots, unknown-duration sequential publication and safe independent Arc readers; safe standard-heap graph ownership/concurrent readers implemented; safe std growing sequential and owning sparse musical sessions/context lifetime implemented; C acquire/release pending |
| Resume/result seeding | publication/sparse/waveform | Validated owned overview checkpoint, source/fingerprint compatibility, inverse quantization and atomic native preflight; C tail difference documented below |
| External validated result builder | [builder.rs](../../rust/src/builder.rs), [native_validation.rs](../../rust/src/native_validation.rs), [owned_result.rs](../../rust/src/owned_result.rs) | Encoded subset plus native graph/provenance/session-state validation and deep ownership; C allocator/API boundary pending |
| S4 onset/BPM/local grid | [analysis.rs](../../rust/src/analysis.rs), session/sparse/publication | Default broadband analysis integrated; exact TEMP/LGRD C comparisons, focus and locking; experimental onset profiles pending |
| S6 global grid/dynamic tempo/revisions | [global_analysis.rs](../../rust/src/global_analysis.rs), session/sparse/publication | Default windows, dynamic grids, revision identities, locked conflict and explicit acceptance integrated; exact unaffected comparisons and explicit corrected gap/capacity expectations |
| Musical key/meter/downbeat | [key_analysis.rs](../../rust/src/key_analysis.rs), analysis | Default C profiles integrated; host-math MKEY and MTRD reference checks pass; portable key score rounding boundary remains open; original accuracy gates remain failed |
| Quality/confidence calibration | analysis/session/sparse/publication | BPM LUT/model 1867860160 integrated; exact CONF comparisons; fresh accuracy qualification remains open |
| POSIX/Windows file and WAV adapters | [wav.rs](../../rust/src/wav.rs) | Borrowed and constant-storage streaming WAV framing/block decode; filesystem ownership remains consumer-side |
| Analyze/inspect/validate/version/corpus tools | [wav_to_apta.rs](../../rust/examples/wav_to_apta.rs) | Waveform and default musical desktop modes; eight waveform/nine musical WAV smoke cases and exact C musical bytes; additive native analyze/inspect/validate/version/WAV batch commands; C CLI parity pending |
| Push/pull/installed/package/ESP examples | examples | Push/WAV-to-container example implemented; others pending |
| Direct native Rust consumers | portable Cargo + consumer-owned adapter | Experimental Pajoniiir lease-checked PCM worker, retained Deck generations, continuous multi-segment/global-cache transport and sparse/detail waveform windows; production/embedded gates remain separate |
| C API/ABI and frozen 1.0 consumers | future FFI | Deferred separate workstream; C remains installed product |
| CMake/pkg-config/shared/static packages | root build future FFI | Cargo additive only |
| Linux, Windows/MSVC, ILP32 | platform CI | x86_64 host tests; AArch64 core and i686/MSVC workspace compile checks; actual i686 SSE2 C/Rust execution established; default x87 differs; Windows linking/execution pending SDK environment |
| ESP-IDF ESP32/S3/P4 | ports future Rust integration | Pending compile and physical measurements |
| macOS/big-endian | platform matrix | C macOS community only; big-endian unsupported baseline |
| Conformance/interoperability/fuzz/security/SBOM | tests/tooling | C retained; Rust coverage partial |
| Research/evaluation Python tools | existing tools | Retained, adapt analyzer interface later; no rewrite needed solely for language |

## Initial implementation verification (2026-10-03)

`rust/check.py` passes the combined native/C path: 123 C tests, 34 ordinary Rust
tests in debug and release, four explicitly enabled external-C tests (44 exact
waveform comparisons and strict C container parsing), formatting, Clippy with
warnings denied, and no-default-features library compilation. Eight 70,001-frame
synthetic WAV cases (four encodings, mono/stereo) produce three-column containers
accepted by the C strict reader. Existing-output protection is checked too.
A separate AArch64 library compile succeeds; it is not target execution.

Tests: [container](../../rust/tests/container_conformance.rs),
[PCM/waveform](../../rust/tests/waveform.rs), [session](../../rust/tests/session.rs),
[allocation counter](../../rust/tests/session_allocation.rs),
[WAV](../../rust/tests/wav.rs), [integrated pipeline](../../rust/tests/pipeline.rs).
Evidence: `combined-check.log`, `c-gcc-sanitized-test.log`, and
`combined/smoke-waveform.apta` under the external evidence directory above.
No C product source was changed. No commits, pushes, issues, PRs or releases
were made. The GitHub CI step is authored, not remotely executed.

Independent agent review fixed: valid noncanonical container placement,
permissive reserved-column normalization, unsupported compression status,
completed-session cancellation behavior and S32 near-endpoint clipping after
F32 rounding. These are fixes to this Rust implementation; they do not claim to
resolve historical DJ algorithm failures. The retained C stereo clipping
provenance limitation remains open.

Native API differences remain explicit: PCM representation may vary between
pushes, source ranges are sequential, only complete
columns publish before EOF, and WAV status errors are native Rust errors. None
changes the existing C contract, whose replacement adapter remains pending.

## Waveform result and streaming continuation (2026-10-03)

Preserved all initial uncommitted work and the C reference. Rechecked the later
DSP ref against `1.1.0`: only key source differs; no META, WDTL or session changes
were applicable. Lead owns shared types, container integration, runner and docs;
agents owned META, WDTL and session modules with separate independent review.

Implemented:

- META recognized fields and presence (including an empty map), borrowed parsing,
  caller-owned copies and deterministic writing. UTF-8, shortest encodings,
  unsigned top keys, nested encoded-key order and preferred floating encodings
  are checked. C-equivalent limits: 64 top entries, depth 8 and 256 visited
  unknown-value items, 8,192 bytes per unknown string, plus recognized field caps.
  Typed parse/write ignores unknown keys; `copy_canonical` retains validated
  unknown bytes. No metadata allocation or lifetime tied to a destroyed session.
- WDTL level 1: 256 frames per column, 64 columns per tile, sparse tile coverage,
  borrowed columns, caller copies, canonical sorted writing, descriptor/range/
  state/confidence/alias validation. Multiple sections must have globally unique
  tile identities. Result parsing enforces aggregate column/tile caps. Default
  1,024-tile bound limits quadratic identity checks; validated lookup does not
  rescan payload semantics. This does not implement native detail DSP or sparse
  input scheduling.
- `parse_waveform_result` validates WOVR/META/WDTL and exposes borrowed results;
  `parse_waveform` now validates that same supported slice. Both reject other
  recognized analysis sections. The envelope parser remains framing-only.
  `write_waveform_result` emits canonical WOVR, optional WDTL, then optional META.
- Sequential unknown-duration sessions use `TOTAL_FRAMES_UNKNOWN`, cap accepted
  input by caller output storage and resolve length at EOF. Capacity exhaustion
  is distinct from temporary input-queue backpressure. Known and unknown paths
  produce exactly equal quantized columns; processing remains allocation-free.

Explicit native differences and review findings:

- META unknown values obey deterministic nested UTF-8/key/float rules more
  strictly than the C skip walker. Limits use `LimitExceeded`; malformed CBOR
  uses `Corrupt`. This is a native API, not C status-code compatibility.
- Permissive waveform/detail views normalize reserved column flags and absent
  band bytes before canonical writing. C's permissive copy retains those bytes.
- WDTL rejects a whole represented column starting at or beyond EOF; only the
  final column may be truncated (normative `specification/waveform.md`). The C
  reader/writer accepts that malformed geometry. C source remains unchanged.
- The C WDTL reader permits FINAL tiles with unknown duration; its writer refuses
  them. The native payload reader/writer preserves that asymmetry. Container
  overview constraints still apply independently.

### Sequential pull ownership

`pull::PullSession` owns one `PullSource` and a private sequential session.
`PullBlock` borrows PCM and a release callback; its drop guard calls release once
on success, validation failure, capacity failure or cancellation. No block is
retained across processing calls. EOF/WouldBlock/source errors transfer no block.
Source errors are terminal; WouldBlock is retryable. `into_inner` consumes the
adapter to return the source, preventing source substitution during processing.

Each call issues at most one read and consumes at most one 256-frame step within
the frame budget. Zero budget fields retain their unlimited convention; the
adapter may use less than the permitted work. Known-length sources complete
without an extra EOF callback; early EOF fails. Unknown sources probe one frame
at full output capacity: EOF succeeds, additional data is released and returns
`BufferTooSmall`. This probe may read one frame that is not accepted. Host callbacks
must return promptly; there is no wall-clock, panic recovery, seek or sparse
callback ABI guarantee. The core remains safe `no_std` without allocation.

### Final combined verification for this continuation

The required `rust/check.py --build-root .../combined --c-build .../c-baseline`
run passed after integration and independent review:

- C Release **123/123**; separate GCC ASan/UBSan **116/116**, explicitly configured
  with `APTA_BUILD_TESTS=ON`.
- Rust **71 ordinary tests** in each debug/release run, plus **5 explicitly run
  external-C tests**. These include 44 exact waveform cases, C strict parsing,
  and four byte-exact C parse/serialize result cases (combined META+WDTL,
  empty META, and existing META/detail fixtures).
- Eight 70,001-frame WAV conversion cases accepted by the strict C reader,
  including existing-output protection.
- Formatting, workspace all-target Clippy with warnings denied, host no-default-
  features compilation, and separate AArch64 no-default-features compilation.
  AArch64 is compilation evidence only; minimum Rust 1.81 remains unverified.
- Metadata tests include every binary16 encoding and 32,768 deterministic
  adversarial nested-CBOR cases. This is bounded regression coverage, not a
  libFuzzer campaign. Allocation counters cover known/unknown push and pull.
- Knowledge validation passed (15 projects, 86 notes, zero broken links).

Evidence remains outside source under
`/home/shome/.local/share/libapta-audio/rust-rewrite/`: `combined-check.log`,
`c-gcc-sanitized-test.log`, `knowledge-validation.log`,
`workflow-pins-current.log`, and the combined build/oracle outputs.
Clang is still unavailable. The workflow audit still fails on five unpinned
external actions in the three unchanged workflows named above. No C product
source, host services or hardware changed. No commits, pushes, upstream messages,
issues, PRs, merges or releases were made.

Tests added: [META](../../rust/tests/meta.rs), [detail](../../rust/tests/detail.rs),
[integrated result](../../rust/tests/waveform_result.rs),
[pull](../../rust/tests/pull.rs), and the
[C reserialization oracle](../../rust/tests/fixtures/container_oracle.c).
Session tests and the shared allocation counter were extended. Independent
review covered module semantics, integration, aggregate bounds, ownership,
cancellation and wire equivalence; findings and deliberate C differences are
recorded above. Full API/ABI, analysis, scheduling and platform replacement
remain incomplete.

## Complete payload and streaming continuation (2026-10-03)

The persistent replacement goal is active. All pre-existing Rust work and C
source remain preserved. Ownership for this continuation: lead owns shared
native types, root modules, result/container integration, runner and canonical
documentation; agents own TEMP/LGRD, GGRD/REVN/external validation, DJ payloads,
and stream transport/output in separate files. Independent reviews rotate across
those owners. Later-branch inspection found no changes to affected serialization,
builder, grid-position or grid-match source.

### Acceptance matrix for the current result milestone

| Capability | Implemented behavior | Validation command / evidence | Remaining limitation |
|---|---|---|---|
| TEMP/LGRD | Bounded borrowed payloads, native copies and canonical fields; selected tempo agreement | `cargo test -p libapta --test tempo --test result`; checked-in container fixtures | DSP generation and full C result ownership pending |
| GGRD/REVN | Segmented/explicit/hybrid grids, revision links, checked signed-ordinal Q32 positions | `cargo test -p libapta --test grid --test result`; C canonical oracle | Native-only coverage/representations supported by typed model below |
| MKEY/MTRD/CONF | Bounded views/copies, strict records and ordering, meter/grid and quality target validation | `cargo test -p libapta --test dj --test result`; independent DJ fixture | Native key/meter/calibration analysis pending |
| Full buffer results | All recognized payloads validated before publication; canonical writing and aggregate limits | `APTA_C_CONTAINER_ORACLE=.../combined/container-oracle cargo test -p libapta --test result -- --include-ignored`; eight original fixtures plus combined result byte-exact | Existing waveform-only API deliberately remains fail-closed on analysis sections |
| External construction | Stronger native validation and independent encoded caller storage | `cargo test -p libapta --test builder --test result_allocation` | Encoded API requires overview/one grid coverage; native graph API below handles broader representations; C allocators pending |
| Selective stream input | Small caller scratch, CRC of skipped sections, retained selected payloads and dependencies, source-size stability | `cargo test -p libapta --test stream`; 96 unchanged-C selection comparisons | Combined run and independent review pass; native callback/API differences documented below |
| Stream output | Record-wise canonical emission with fixed buffers, partial progress, seek/flush and preflight validation | `cargo test -p libapta --test stream_write` | Combined run and independent review pass; native callback/API differences documented below |
| Allocation and retention | No heap use in payload parse/copy/write, encoded finalize or stream input; retained caller storage survives input destruction | `cargo test -p libapta --test result_allocation` | C allocator ABI and bounded generation pool pending |

Wire reserialization and external construction are distinct APIs because the C
reader accepts some values its builder rejects. `result::write` preserves wire
acceptance; `builder::finalize` applies the stronger serializable construction
subset. Error semantics remain native Rust: malformed wire uses `Corrupt`,
invalid native values use `InvalidArgument`, exhausted bounds use `LimitExceeded`
or `BufferTooSmall`, and invalid callback progress uses `Source`.

MTRD validation keeps monotonic global-grid cursors; it does not rescan all beats
for every meter segment. The whole-frame coordinate and ordinal must match,
including beats with nonzero Q32 fractions. Pending streaming differences from
the C implementation are recorded and tested rather than silently weakened:
multiple WDTL sections follow the normative registry, and meter references are
checked against present encoded grids even when those grids are unrequested.

### Combined verification and explicit differences

Required combined command passed after integration and independent review:

```bash
python3 rust/check.py \
  --build-root /home/shome/.local/share/libapta-audio/rust-rewrite/combined \
  --c-build /home/shome/.local/share/libapta-audio/rust-rewrite/c-baseline
```

Evidence: `result-combined-check-rerun.log` under the external evidence root.
C Release **123/123**, Rust **121** ordinary tests in each debug/release run,
and **7** explicitly enabled external-C tests pass. External coverage includes
nine complete canonical parse/reserialize comparisons and **96** selective
stream feature-mask comparisons (eight fixtures times twelve masks), in addition
to existing waveform oracles. Formatting, all-target Clippy, host no-default-
features compilation and eight WAV interchange cases pass. A separate AArch64
no-default-features library compilation also passes; it is not target execution.
Tests demonstrate zero
allocation for full parse/copy/write, external encoded finalize and stream
input/output. Stream output uses fixed record buffers and at most 144 bytes per
callback request. Input handles a 1 MiB skipped section with 17-byte scratch and
zero retained payload bytes.

The first combined attempt passed 122 C tests and failed source packaging because
CPack copied a changing Cargo incremental lock from the ignored root `target/`.
The build tree was preserved at external `preserved-cargo-target-20261003`.
`cmake/APTAPackaging.cmake` now excludes generated `target/` directories, and the
existing archive test checks their absence. C implementation source is unchanged;
this is an additive packaging correction. All later Cargo commands use external
`CARGO_TARGET_DIR`. No sanitizer rerun is implied by the Release result.

Native stream semantics preserve the C stream parser's feature-mask distinction:
key/meter alone do not add `CONFIDENCE`. Full buffer parsing still does. Validation
only grid/tempo dependencies do not expose unrequested confidence or grid views.
Three-band selection uses the overview storage view. Native numeric limits are
explicit Rust limits, not C's zero-means-default initializer convention. Scratch
may be any nonempty caller buffer up to the configured cap. Selected payloads
remain encoded in caller-owned storage rather than allocated C structures.
CONF records are filtered to actually requested/materialized features. Unsupported
quality target bits fail rather than becoming materialized records.

External construction covers serializable results. The C in-memory builder also
supports empty/feature-incomplete results, provenance/session-state fields,
multiple grid coverage ranges and values its wire writer/reader cannot represent.
Those are now represented by the native typed ownership model described below. Streaming output deliberately uses
stronger external preflight; `result::write` remains the wire roundtrip path.
Tempo-period coherence uses the exact rational form of C's one-millibpm builder
tolerance; target-specific long-double rounding at pathological boundaries is
not claimed identical.

The migration remains incomplete. Runtime scheduling/generations, remaining DSP,
C ABI, packaging, adapters/tools and platform execution still require their own
contract acceptance. No algorithm improvement, fresh holdout result, maintainer
approval or hardware qualification is claimed.

## Native typed ownership and publication continuation

`native_validation::validate` accepts the full native graph independently of
wire serialization: selected-only tempo, multiple grid coverage ranges,
explicit local grids, unknown confidence, native provenance and session/result
info. `owned_result::requirements` checks exact retained graph bytes before
`copy` or transactional `replace` mutates caller storage. Copies preserve
metadata bytes and compact referenced waveform/detail columns, including
aliased ranges; unused backing columns are excluded. Owned results can outlive
all input buffers and be read concurrently. Borrowed views prevent replacement.

`result::from_native` converts the serializable subset using caller tile
descriptors and full preflight. Wire-inexpressible representations fail explicitly;
provenance, lineage and native result generation are not container fields.
Use the compact owned view when importing aliased source columns.

| Capability | Implemented behavior | Validation command / evidence | Remaining limitation |
|---|---|---|---|
| Native external validation | Source/info/provenance, cross-feature and full in-memory grid constraints | `cargo test -p libapta --test native_validation`; 28 C builder scenarios in `native_result_oracle` | Exact rational tempo-period tolerance retained; pathological target long-double rounding not claimed identical |
| Native ownership | Deep copy, packed referenced data, transactional replacement, byte/count limits, borrowed lifetime and independent concurrent reads | `cargo test -p libapta --test owned_result --test result_allocation`; C owner comparison and compile-fail borrow test | Caller storage; C allocator and binary layouts remain pending |
| Native to container | Fully validated wire subset, exact all-section output | `cargo test -p libapta --test native_wire`; explicit C oracle test | Native-only fields/representations cannot all be serialized by version 1 |
| Two-slot publication | Initial empty generation, retained leases, fixed caller storage, planned complete overview capacity | `cargo test -p libapta --test publication --lib` | Five unchanged-C traces and independent review pass; sequential known-duration overview only, single thread of pool control |

The native ownership milestone passed the required combined command; evidence
is `native-owned-combined-check.log` in the external evidence root. This run
precedes the subsequent publication integration and does not certify that slice.
C source remains unchanged. Native trusted-session construction is crate-private;
external callers cannot bypass external-import validation with session origins.
No result slot uses a serialized container as its universal representation.

### Publication milestone verification

`publication-combined-check.log` records the required combined runner passing:
C Release **123/123**, Rust **156 tests including doctests** in both debug and
release, and **11 explicitly enabled external-C tests**. Formatting, all-target
Clippy, host no-default-features and eight WAV interchange cases pass. A separate
AArch64 no-default-features library compile also passes; no target execution is
implied. The checked-in allocation counter now includes pool creation, typed
storage, push/EOF/process, acquisition/cloning and retained reads after session
destruction. C implementation source remains unchanged.

Five test-only C lifecycle traces compare generation, state, changed/available
features, exact quantized waveform fields and confidence. They cover initial
empty publication, state-only first-push/EOF generations, EOF before processing,
publication failure after consumed PCM, release/retry, cancellation rollback,
completion rollback and retained results after destruction. Successful processing
can publish both a waveform generation and a completed-state generation. Native
`Progress` is explicitly mapped to C status in the oracle; this is not a C ABI.
The oracle uses one mono column, supplemented by native multi-column, final-tail,
capacity/overflow and cloned-lease tests. Concurrent acquisition/release, unknown
length publication and full C workspace-layout parity remain open. Sparse work
continues in the next milestone below.

### Sparse runtime and scheduler milestone

`SparseSession` retains disjoint accepted ranges independently of its completed
column coverage. Push accepts at most 4096 frames up to the next overlap; a block
starting inside accepted coverage conflicts. Caller-owned fixed node storage,
dense accumulators and snapshot arrays make resource exhaustion explicit. Before
EOF, a short last column remains incomplete. Published spans contain completed
columns in source order and preserve holes. A session can complete with a Partial
overview; trusted native validation permits that C runtime behavior while the
external builder retains its stricter Completed/Final rule.

`PublishedSparseSession::new_scheduled` adds caller-owned request slots. Policy
covers priorities, +8 aging, deadline/FIFO ties, focus, demand gaps, cancellation
and coarse request progress. Cancelled/satisfied requests retain their slots and
IDs. Processing refreshes request progress before waveform publication and ages
requests once after successful work publication, before final-state publication.
Only overview requests are supported by this slice.

Expanded C traces corrected the earlier publication retry assumption: a retry
may consume more queued PCM and then publish one accumulated snapshot. After
slot exhaustion, a state-only cancellation or EOF snapshot temporarily omits the
overview, matching C's pending-completion flags. A later process reconstructs
coverage; terminal cancellation cannot republish it. These behaviors are covered
by ten sparse C scenarios and sequential counterparts. Native focused tests
also cover retained clones, byte/span limits, gap/fragment order and partial-tail
quantization. `sparse_oracle.rs` compares every published span and column exactly.

| Capability | Implemented behavior | Validation / evidence | Remaining limitation |
|---|---|---|---|
| Sparse overview | Prefix admission, overlap conflicts, bounded nodes/ranges, complete-column coverage, EOF holes and budgets | `cargo test -p libapta --test sparse --test sparse_publication`; `APTA_C_SPARSE_ORACLE=.../combined/sparse-oracle cargo test -p libapta --test sparse_oracle -- --ignored` | Known duration; dense accumulators and conservative snapshot capacity; full platform planner remains pending |
| Request policy | Sixteen retained slots, score/deadline/FIFO/aging, focus/demand gaps and progress | `cargo test -p libapta --test scheduler --lib`; six exact C scenarios and independent review pass | Overview only; no clock ownership/time budget or other feature dependencies |
| Scheduled publication | State transactions, immutable slots, request refresh/aging order and allocation-free buffers | Sparse/publication tests; all-target Clippy passed during integration | Combined runner and scheduler C oracle pass; C concurrency/allocator boundary remains open |

The sparse/scheduler milestone passed the required combined runner; evidence:
`sparse-scheduler-combined-check.log` under the external evidence root.
C Release **123/123**, Rust **178 tests including doctests** per debug/release
run, and **14 explicitly enabled external-C tests** passed. Ten sparse scenarios,
three sequential pending-publication counterparts and six scheduler scenarios
are included. Formatting, all-target Clippy, host no-default-features compilation
and eight WAV interchange cases passed. Independent review corrected the
unknown-duration scheduler's background start to use the contiguous accepted
prefix. Allocation instrumentation includes scheduled sparse creation, request/
focus/demand, processing, exhaustion recovery, EOF and retained leases.

### Checkpoint seeding and scheduled pull milestone

Checkpoint seeding accepts an already validated `OwnedResult`,
checks source geometry/fingerprint policy and overview resolution, then copies
inverse-quantized accumulator state while retaining Created and its generation.
Native storage preflight is atomic; C resource failure has undocumented partial
mutation. C's seeded short-tail transient can extend beyond declared EOF before
end-of-input; the native model retains bounded source extents. Both differences
are recorded by explicit tests; complete seed behavior parity is not claimed.

The pull adapter reuses absolute-offset `PullSource` and exactly-once borrowed
block release. Scheduled demand provides seeking without a separate seek callback.
Transactional Failed-state publication is required for source errors. The slice
compares callback/release/cancel/EOF ordering against the effective C activation
wrappers, including blocked publication and retry.

| Capability | Implemented behavior | Validation / evidence | Remaining limitation |
|---|---|---|---|
| Checkpoint seeding | Created-only source/fingerprint checks, exact C inverse quantization, repeated seeding and independent input lifetime | `cargo test -p libapta --test seed --test seed_oracle -- --include-ignored` with `APTA_C_SEED_ORACLE`; thirteen exact C scenarios | Native preflight is atomic; seeded transient tails stay inside declared EOF where C can exceed it; these are explicit behavior differences |
| Scheduled pull/seek | Absolute-offset reads from scheduled demand, partial blocks, WouldBlock, exactly-once release, transactional source failure and cancellation | `cargo test -p libapta --test sparse_pull --test sparse_pull_oracle -- --include-ignored` with `APTA_C_SPARSE_PULL_ORACLE`; sixteen C scenarios | Known duration for bounded publication; callback latency excluded from processing budget; C ABI still pending |
| Allocation and retained lifetime | Seeded pull creation/read/release/EOF/publication and post-destruction snapshot | `cargo test -p libapta --test result_allocation` | Caller storage; final C allocator/refcount/concurrency boundary remains open |

`seed-pull-combined-check.log` records the required combined runner passing:
C Release **123/123**, Rust **187 tests including doctests** in each debug/release
run, and **17 explicitly enabled external-C tests**. Formatting, all-target
Clippy, host no-default-features and eight WAV interchange cases passed. Each
consequential implementation received independent review. The expanded pull
oracle found and corrected Failed + cancellation error precedence: InvalidState
for that transition, Source for an ordinary terminal pull retry.

The unchanged C bounded-slot implementation explicitly rejects unknown duration
(`src/core/apta_result_pool_layout.c`, `tests/unit/result_pool_layout.c`). The
native bounded publication limit therefore matches this C profile. Nonbounded
unknown-duration result publication remains part of later allocator/runtime
acceptance; existing native sequential pull supports unknown input separately.

### Historical continuation at pause: soft processing clock and waveform analysis

Clock injection is being added without changing existing frame/step budget
literals. It must initialize a saturating deadline, treat a zero initial clock
value as disabled, check after each chunk and exclude source callback latency,
as the C implementation does. No host clock or service is owned by the core.

Independent three-band and detail kernels are being ported from the inspected
baseline. Three-band filter/quantization order and detail cache eviction, pinned
runs, eager push processing and replay remain distinct contracts. Float kernel
comparisons start with bit identity; quantized columns and canonical bytes must
remain exact. Integration, independent reviews and a new combined check are
required before these active additions enter the accepted matrix.

## Next executable handoff

Continue in this checkout on `rust-rewrite`; preserve all uncommitted work.
Inspect live status before editing. Run Cargo with an external target directory:

```bash
cd /home/shome/p/libapta-audio
git status --short --branch
git remote -v
CARGO_TARGET_DIR=/home/shome/.local/share/libapta-audio/rust-rewrite/combined/cargo-target cargo test --workspace --locked
python3 rust/check.py \
  --build-root /home/shome/.local/share/libapta-audio/rust-rewrite/combined \
  --c-build /home/shome/.local/share/libapta-audio/rust-rewrite/c-baseline
```

Continue from the latest feature-enabled overview seeding acceptance section below.
This bounded session stops at that milestone. Further onset/tempo/grids/key/meter/
confidence work needs a new task authorization. Preserve the pending
nonbounded runtime, C ABI/allocator/concurrency and platform acceptance items. New slices must pass focused
oracles, independent review and combined checks before acceptance. A safe single-thread RefCell pool
does not satisfy concurrent C acquire/release; retain that acceptance item until
the final allocator/FFI boundary is implemented and independently reviewed.

No frozen accuracy holdouts, push, issue, PR, release, hardware operation or
host-service change is authorized. Full C ABI/platform replacement remains
pending; no maintainer approval or completed rewrite is claimed.


## Historical paused checkpoint — 2026-10-03

Paused at the user's explicit request because concurrent agent work was placing
excessive load on the machine. The persistent goal is **paused**. All three
workers were interrupted. No Cargo/rustc/combined-runner/CTest/CMake build process
was found running at the pause check. Preserve every working-tree file; no reset,
clean, branch switch, commit or publication was performed. Resume with the lead
alone by default; do not restart concurrent workers without the user's agreement.

### Last accepted integrated checkpoint

`seed-pull-combined-check.log` remains the latest complete combined verification:
123 C tests, 187 Rust tests including doctests per debug/release run, 17 external-C
tests, format/Clippy/no-default-features checks and eight WAV interchange cases.
The active clock and DSP additions below were made afterward and have not passed
a fresh combined run. All evidence is under
`/home/shome/.local/share/libapta-audio/rust-rewrite/`.

### Preserved work after that checkpoint

- `deadline.rs`, timed Session/SparseSession hooks, and public
  `process_with_clock` methods in publication and scheduled pull are implemented.
  Existing WorkBudget literals remain unchanged. The root module exports the
  private deadline module. Focused tests are in `tests/deadline.rs`; inspect the
  actual clock-oracle files and current results before resuming.
- Clock oracle investigation found an unresolved observable difference: C's
  effective overview process also makes four deadline clock reads at the S4,
  S6, key and meter stage boundaries, even when those features are not requested.
  For one tested pull call C reports six clock calls, native two; source read and
  release both precede deadline initialization. Do not weaken or hide this test.
  Decide how to preserve these calls in the integrated runtime before accepting
  the clock slice; future analysis must share the same deadline.
- `band.rs`, `tests/band.rs`, and `fixtures/band_oracle.c` are present and exported.
  The agent reported three tests passing with 63 C comparisons (nine rates times
  seven original signals), bit-identical filter outputs and exact quantized
  columns. The kernel is **not yet integrated** into sparse/session processing.
  Proposed integration: optional caller-owned BandSums per overview column plus
  one persistent filter, attached while Created. Preserve scheduled processing
  order and filter history across seeks. The proposed private `apply_complete`
  helper was discussed but not authorized/implemented at the interruption;
  inspect the file before deciding. Public checked apply must remain validated.
- The band oracle confirms a C distinction: heap publication advertises the
  three-band feature, bounded publication omits its bit despite identical band
  data/flags. Record this explicitly; do not claim complete feature-mask parity.
- `detail_analysis.rs`, `tests/detail_analysis.rs`, and
  `fixtures/detail_analysis_oracle.c` are present and exported. Agent-reported
  seven tests pass with five direct C kernel scenarios: exact tile geometry,
  states/confidence, quantized columns, cache eviction/protection and pinned runs.
  This is a **kernel oracle**, not public session integration. Integration must
  preserve eager work during accepted push, replay rules, scheduler protection,
  cache-degradation semantics and publication. Completed sessions can retain
  Partial detail tiles; trusted validation will need a source-backed extension.
- `rust/check.py` includes seed/pull/scheduler/sparse oracles. It does not yet
  necessarily build or run the new clock/band/detail oracles; inspect and extend
  it once those slices are integrated. No later full verification is implied.

### Exact resume order

1. Read this checkpoint and inspect live branch, remote, status and processes.
   Do not restart the stopped workers automatically.
2. Inspect current deadline/band/detail source and tests; reconcile the explicit
   clock callback-count discrepancy against effective C wrappers.
3. Integrate three-band and detail kernels with caller-owned storage, native
   publication, scheduler dependencies and resource plans. Keep C reference
   source unchanged and run focused oracles before combined checks.
4. Run the required combined command above with external build directories,
   update this matrix and the knowledge index, and validate the notebook.
5. Continue onset/tempo/grids/key/meter/confidence, then C ABI/allocators,
   packaging, tools and platform acceptance. The full replacement is unfinished.

### Completion estimate at pause

Approximately **35% of the full software replacement**, with a broad **30–40%**
uncertainty range based on remaining effort rather than lines or test counts.
Result model/container work is mostly complete; bounded overview runtime is
substantial. Most musical analysis, C ABI/allocator/concurrency compatibility,
consumer packaging, full tools and platform integration remain. Standalone DSP
kernels and compile-only target checks do not count as completed integration or
hardware acceptance. This estimate is not a completion or release claim.

### Checkpoint publication authorization

After pausing, the user explicitly authorized committing and pushing the current
checkpoint to `origin/rust-rewrite`. This authorizes checkpoint publication only;
the implementation goal remains paused and the unfinished clock/DSP work above
is preserved without a new full verification claim.


## Waveform analysis continuation — 2026-10-04

The user resumed implementation, requested core work before the outside layer,
and authorized bounded parallel workers with lower-cost/low-reasoning settings.
The historical pause above no longer directs current work. No push or hardware
operation was performed. C remains the reference and installed product.

### Integrated scope

- Cooperative clocks preserve all four disabled-analysis boundary reads from
  the effective C wrapper chain, after successful waveform processing and before
  completion. Twelve public-C traces cover callback count/order, zero and saturated
  deadlines, chunk limits, source failures/WouldBlock and callback cancellation.
  Timed sequential pull adds four exact C traces, starting its deadline after
  source read/release; source callbacks remain outside the cooperative bound.
- Three-band caller storage attaches while Created to sequential/pull/sparse and
  published sessions. Persistent filters follow actual processing order across
  sparse scheduling. Sixty-three signal/rate cases compare float bits and complete
  quantized columns; a public-C sparse scenario verifies priority reversal,
  discontinuities, short EOF and retained published columns. Native result masks
  include three-band when columns carry it; the C bounded pool omits the bit.
  This explicit native difference does not affect column bytes. Band-enabled
  checkpoint seeding was Unsupported at this recorded milestone; the later
  feature-enabled overview seeding section supersedes that limitation.
- Sequential, pull and sparse sessions eagerly accumulate accepted detail PCM into four caller-owned
  cache tiles. Publication deep-copies tiles/columns into both preflighted result
  slots. Detail scratch requires four descriptors and 256 columns; aggregate
  retained-byte/column limits include worst-case overview plus detail capacity.
  A public-C trace checks eager detail output while only one overview frame is
  processed, then partial EOF tile geometry/state/columns. Kernel comparisons
  separately cover eviction/protection/pinned runs. Trusted native publication
  permits Completed + Partial detail, while external builder rules stay stricter.
  Sequential known/unknown-duration detail also matches two public-C traces and
  retains independent copied snapshots after session destruction. Sequential
  immutable publication also checks eager/EOF C output, retained-slot exhaustion,
  EOF rollback/retry and resource admission before accepting input.
- Attached sparse detail enables request/focus protection and aligned detail replay.
  Thirteen public-C scheduler traces check cache degradation/eviction, cancellation,
  partial-column skipping, EOF, priority/deadline/FIFO/aging, mixed-feature progress,
  retained slots and exact state/feature-mask/generation traces. Sixteen scheduled
  pull traces verify callbacks, source failures/cancellation, retained slots and
  detail output. As in C, public demands prioritize detail replay while the built-in
  pull loop asks for overview gaps. Simultaneous overview/detail publication uses
  C's overview changed-mask precedence; detail-only publication uses the detail bit.
  Failure-path comparisons preserve C's ordering of overview publication, aging,
  detail request refresh and detail-only publication. Effective CMake symbol
  renaming matters: public detail demand uses aged/deadline scores, but replay
  acceptance reselects by raw priority/FIFO without aging. This C inconsistency is
  preserved and directly tested; a public demand can therefore differ from the
  replay that C will accept. Native invalid-float preflight remains atomic.
- Combined allocation instrumentation covers band/detail processing, focus and
  overview requests, retained clones, slot exhaustion/retry, EOF tails and result
  lifetime beyond the session. A cache-eviction/replay path verifies zero allocation
  and unchanged overview columns/band history. Sequential band/detail push/pull
  also allocate nothing.
- The combined runner now compiles/registers clock, band, detail kernel and public
  detail-session, scheduler and scheduled-pull oracles. External-C comparisons
  also run in optimized Rust builds. `--jobs` defaults to two and bounds C build/CTest, Cargo
  build and Rust test concurrency. Generated evidence stays outside the checkout.

### Remaining core boundary

This is not completed core replacement. Feature-enabled overview seeding is now
accepted by the later section; restoring band/filter/detail internal state is not
part of the C seeding contract. Raw sequential sessions support caller-copied detail; sequential
and sparse publication support immutable slots.
Standalone `Scheduler::new` stays overview-only; attaching detail through the
complete sparse session enables the policy with its required cache. Onset/S4, S6/global/dynamic grids, native key/meter and
calibrated quality are still unported analysis stages. Nonbounded ownership,
concurrent acquire/release and full workspace/allocation-class contracts remain.
Only then can the outside C ABI, distribution, CLI and platform layer be replaced.


### Integrated verification

The required runner passed on 2026-10-04 with `--jobs 2`, using the unchanged
`c-baseline` build and external `combined` build root. Evidence:
`/home/shome/.local/share/libapta-audio/rust-rewrite/waveform-core-combined-check.log`.
This covers C Release, Rust debug/release and all registered external-C tests,
formatting, Clippy, no-default-features and eight strict C WAV interchange cases.
It establishes the integrated scope above, not the remaining core/outside gates.


Final integrated totals: **123/123 C tests**, **214 Rust tests** (including
unit/integration/doctests) and **27 external-C test groups**, in each Rust debug
and release profile. Format/Clippy/no-default-features, allocation instrumentation
and all eight WAV interchange cases passed. The final run includes the sequential
pending-detail-to-overview retry mask regression. `git diff --check` and notebook
validation also passed; changes remain local and no push was performed.


## Feature-enabled overview seeding — 2026-10-04

### Accepted contract and call order

This milestone closes the Unsupported guard for overview seeding with three-band
and/or detail attached. It does not introduce a richer checkpoint format or restore
internal analysis from published output. Create `PublishedSparseSession`, attach
caller-owned band/detail storage and publication scratch/slots, then seed the
validated `OwnedResult` while Created, before input acceptance. Repeat seeds only
while Created. A scheduled pull source wraps the seeded Created session before any
processing. Feature attachment after seeding remains rejected by the existing APIs.

Unchanged compiled public C calls establish that only overview peaks, RMS,
clipping and accepted ranges are restored. Overview quantization is reconstructed
using C's arithmetic, rather than copied verbatim. Checkpoint band bytes and flags
are discarded. With bands attached, seeded columns publish HAS_3BAND with zero band
bytes; band sums and filter history remain fresh until new overview PCM processing.
Checkpoint detail tiles are ignored even when attached detail is enabled: the cache
starts empty. Detail demand/replay can recover seeded regions without adding
overview samples, processed frames or band history. No checkpoint generation,
lineage, metadata, tempo/grid/key/meter/confidence evidence is installed. Seeding
retains Created and the current initial generation; it does not publish.

The oracle also established immediate EOF detail snapshot state: an already
complete resident run covering the final tile is Final in the Draining publication.
Native snapshot construction now observes signalled EOF without mutating cached
completion state, so publication exhaustion/rollback remains transactional. Invalid
floating PCM is preflighted before the first sparse state publication as well as
before working accumulation. Native rejects nonfinite PCM; C substitutes zero.

Preserved native/C differences: atomic native seed resource preflight where C may
partially mutate, clipped native transient seeded tail extents where C can exceed
EOF, and native band availability derived from column flags where C's bounded pool
omits the feature bit. Exact trace comparison normalizes only the last mask bit and
the documented C transient tail range; quantized columns, remaining masks, ranges,
generations, states and detail output compare exactly. Public replay selection
keeps aged/deadline ordering, acceptance keeps raw priority/FIFO, and automatic
scheduled pull keeps overview-gap selection. Overview publication takes precedence
over a pending detail changed mask.

### Coverage and evidence

- `seed_oracle.rs` / `fixtures/seed_oracle.c`: the original thirteen exact scenarios
  and native tail exception remain; the new matrix executes **20 scenarios in all
  four feature combinations (80 exact lifecycle comparisons)**. It covers sparse
  and full seeds, checkpoints with/without band output, ignored checkpoint detail,
  short final columns, repeated seeds, source/resolution/identity/EOF rejection,
  noncontiguous new PCM, fresh filters, detail replay into seeded ranges, retained
  slots/exhaustion/retry and changed-mask precedence. Opposite-polarity replay and
  subsequent PCM expose accidental filter mutation. Native tests additionally
  prove capacity failure atomicity, subsequent usability, nonfinite resume
  rejection and retained overview/detail after session destruction.
- `detail_pull_oracle.rs` / `fixtures/detail_pull_oracle.c`: the existing sixteen
  scenarios remain plus two feature-enabled seeded pull scenarios (prefix and
  sparse coverage). Public demand selects seeded detail while automatic reads
  select overview gaps. Exact callback ranges, releases, state/generation/mask
  traces and quantized overview/detail output compare against unchanged C.
- The existing isolated `result_allocation` counter includes feature-enabled
  seeded scheduled pull, overview resume, seeded-region detail replay and retained
  immutable publication. Its original eviction/replay path still runs separately
  inside the same test executable. No second allocation counter test was added.
- Existing seed, band, detail scheduler/pull, immutable-publication and allocation
  tests remain in the combined runner. No new oracle registration is needed:
  `rust/check.py` already runs both extended oracles in debug and release.

Baseline evidence:
`/home/shome/.local/share/libapta-audio/rust-rewrite/checkpoint-feature-seeding-baseline.log`.
Final required combined command (`--jobs 2`, external `combined` build root and
unchanged `c-baseline` library):
`/home/shome/.local/share/libapta-audio/rust-rewrite/checkpoint-feature-seeding-combined-check.log`.
The final combined runner passed: **123/123 C tests**, **216 Rust tests including
unit/integration/doctests**, and **28 explicitly enabled external-C test groups**
in each Rust debug and release profile. All 80 new feature-matrix comparisons
and the two additional scheduled pull cases run in both profiles. Format,
all-target Clippy, no-default-features, zero-allocation instrumentation and all
eight strict C WAV interchange cases passed. `git diff --check` and knowledge
validation passed. Tests previously accepted by the baseline remain included.

### Exact remaining boundary

Stop at this milestone. It accepts native overview checkpoint resume in
feature-enabled bounded sparse sessions through processing, detail replay,
scheduled pull and immutable publication. It does not establish full core or
outside replacement. Onset/S4, S6/global/dynamic grids, key/meter/calibrated quality,
nonbounded ownership, concurrent acquisition and workspace/allocation-class
contracts remain unfinished. C ABI, packaging, CLI and platform replacement follow
those core gates. C source, headers, container format and published ABI are unchanged;
no commit, push, issue/PR, deployment, service or hardware operation was performed.


### Subsequent publication authorization

After acceptance, the user authorized committing and pushing the preserved
waveform implementation and feature-enabled overview seeding work to
`origin/rust-rewrite`. The milestone boundary above describes the completed
implementation session; the user subsequently requested an unrestricted
continuation prompt for the remaining rewrite, with core integration before the
outside layer. Publication does not change the remaining acceptance gates.


## Integrated musical analysis continuation — 2026-10-04

This continuation supersedes the historical stop instruction above. It preserves
all waveform/seeding behavior and adds actual PCM-driven default C musical stages
through sequential/sparse processing, cooperative budgets, immutable publication
and native session serialization. C algorithms, headers, ABI and container version
remain unchanged. This is an integrated native software checkpoint, not full C
replacement or renewed algorithm-accuracy acceptance.

### Implemented behavior and caller storage

- [analysis.rs](../../rust/src/analysis.rs): S4 absolute-energy onset bins and
  positive broadband flux, frozen cooperative autocorrelation sweep, candidate
  ordering/relations, lognormal prior, fine refinement, phase fit, ambiguity,
  evidence/focus ranges and local Q32 grid. A scan fills once, evaluates four lags
  per step, then commits atomically. S6 proposal endorsement and metrical/close
  ensemble gates use the default C contract. Public focus and idempotent range
  locking are exposed on sessions and publication wrappers; lock publication
  failure restores the working grid/serial.
- [global_analysis.rs](../../rust/src/global_analysis.rs): S6 2048-frame bins,
  128-bin windows, adjacent tempo merging, bounded segments and explicit beats,
  degraded fallback, dynamic representation, signature/revision identities and
  previous IDs. Overlapping locked ranges conflict at >500 millibpm or >2048
  anchor frames; proposals become Pending. `apply_grid_revision` takes the first
  overlapping segment and updates locked local tempo/period/anchor, then marks
  Applied. Zero/wrong/repeated IDs preserve C errors. Acceptance precedes
  publication: slot exhaustion leaves the accepted revision applied and a later
  process call retries publication; repeated apply returns InvalidState.
- [key_analysis.rs](../../rust/src/key_analysis.rs): default C decimation,
  one-second Goertzel/chroma windows, log compression, Temperley major/minor
  templates, stable ordering, confidence and refresh cadence. Key consumes
  processed PCM; onset/S6 consume accepted PCM. Sparse seeks reset partial key
  windows without clearing accumulated chroma.
- Meter integrates beat strengths, 3/4 versus 4/4 phase selection and downbeat
  coordinates; publication follows S4/S6/key. Calibrated BPM quality preserves
  LUT/model **1867860160**, coverage permille and selected state. These remain
  the existing C algorithms, including their unresolved corpus failures.

Attach before input (and before overview seeding): `enable_tempo`,
`enable_global_grid`, `enable_key`, `enable_meter`, `enable_calibrated_quality`.
Meter and quality require tempo attached. S4 caller arrays each contain at least
4096 `OnsetBin`/f32 entries. S6 requires 16384 bin/flux entries and 3072 beats;
working segments are fixed at eight. Each publication slot needs three tempo
candidates, one local coverage/segment, one global coverage/eight segments/3072
beats, three key candidates, one meter segment and one quality record, as enabled.
Caller-owned working arrays and immutable slot arrays are distinct. Short working
arrays reject attachment. Publication wrappers preflight both slots and count
limits for each attached musical feature before initializing caller storage; an
eight-case test proves failure leaves Created/generation/working arrays intact
and waveform processing usable. Runtime byte-limit/publication failures remain
atomic.
The existing waveform workspace planner does not yet plan these music arrays or
provide aggregate retained-byte/workspace planning across enabled features.

Processing executes waveform/detail publication before analysis, then independently
publishes each changed musical stage. Publication exhaustion preserves retained
results and retries pending working output. Completion waits for onset/S6/key/meter
work, including budget-zero deferral. Sparse completed snapshots may contain
partial waveform coverage and Final musical views, matching C completion snapshots.
`result::from_session_result` serializes an immutable session result while keeping
external builder validation strict: native C snapshots can temporarily disagree
between S4 and S6, carry an older meter, tie candidate scores, select a revision
tempo absent from the old candidate list, or retain a completed Pending revision.
Per-section/range/resource validation remains required; arbitrary external imports
do not gain these trusted-session exceptions.

Two explicit native termination differences are covered: a final partial evidence
scan is consumed once rather than repeatedly restarted, and a rejected ensemble
proposal is not recharged against unchanged evidence/selection/proposal on every
one-step drain call. The unchanged C process can stall in these cases. New evidence
or proposals make ensemble work eligible again. Pull draining performs no further
source reads; each acquired block is still released once before processing.

### Verification and acceptance limits

[tempo_analysis.rs](../../rust/tests/tempo_analysis.rs) and its public-mutation
[C oracle](../../rust/tests/fixtures/tempo_analysis_oracle.c) compare exact TEMP,
LGRD, GGRD, REVN, MKEY, MTRD and CONF payloads. Seven S4 cases cover 8/44.1/48 kHz,
short evidence, ring wrap, partial EOF, budgets, focus and locking. Four S6 cases
include a changing tempo and a running lock with pending/applied revision errors.
Three key cases cover tonal major/minor and broadband input; three meter/quality
cases cover triple/quadruple accents and multiple rates. No numerical tolerance is
used. [musical_publication.rs](../../rust/tests/musical_publication.rs) adds a
whole eight-section container byte comparison against C, retained generations,
slot exhaustion/retry/destruction, sparse partial evidence and revision acceptance
before failed publication. [pull.rs](../../rust/tests/pull.rs) exercises both
known/unknown-duration musical one-step draining and exact read/release counts.
The original isolated session allocation test now also measures all musical stages;
its original paths remain. Core stays no_std, allocator-free and forbids unsafe.
The runner explicitly enables every new C oracle in both debug and release.

Baseline: `/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-baseline.log`.
Final combined evidence:
`/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-combined-check.log`.
The final source-state runner passed **123/123 C tests**, **222 Rust tests**
(unit/integration/doctests) and **33 explicitly enabled external-C groups** in
each debug/release profile. Formatting, all-target Clippy, no-default-features,
the original isolated allocation counters and eight strict WAV interchange cases
passed. AArch64 no-default-features compilation passed; evidence is
`/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-aarch64-check.log`.
`git diff --check` and knowledge validation passed. No original coverage was removed.

### Remaining dependency gates and next work

1. Extend musical public-C lifecycle traces beyond final payload/container parity:
   requested/available/changed feature masks, generation scheduling, clock samples,
   cancellation and all publication failure stages. Native feature availability
   currently derives from attached result content (including confidence/dynamic/
   locking), while C also uses requested capabilities. This checkpoint does not
   establish full musical request-mask parity or exact intermediate generation
   traces. Wire bytes already compare exactly for the accepted cases above.
2. Route musical focus/request masks through sparse demand scheduling and prove
   scheduled-source musical refresh/replay behavior with public C traces. Direct
   tempo focus is supported; musical request-priority/deadline scheduling is not
   yet implemented. Overview seeding continues to ignore musical internal state.
3. Extend S4/S6 acceptance to weak/silent, sparse gaps, long ring replacement,
   ensemble promotion, beat/segment exhaustion, near-limit coordinates and
   optional experimental onset/key profiles. Default profile porting does not
   qualify experimental research or fix original accuracy failures.
4. Finish nonbounded ownership, concurrent acquisition/release, caller workspace
   layout/allocation-class contracts and an integrated feature planner. The native
   two-slot RefCell pool remains single-threaded and known-duration; standalone
   sequential/pull sessions support unknown duration within caller output capacity.
5. Then replace C API/ABI, allocator callbacks, packaging, frozen consumers,
   analyzer/inspect/validate/version/corpus tools and platform software integration.
   The existing desktop example remains waveform-only. No partial Rust shared
   library is published under C's product ABI. Windows/ILP32/ESP-IDF and physical
   hardware acceptance remain open. No services or hardware were operated.

The accepted code is preserved for successive continuation. Start from live Git,
these source-linked remaining gates, and the final combined evidence; do not
restart waveform work or infer whole-library completion from the synthetic matrix.


## Musical lifecycle and runtime continuation — 2026-10-04

This continuation supersedes the preceding next-work descriptions for the
implemented slices below. C source, published headers, container format and
installed product remain unchanged. No full replacement, original algorithm
accuracy or physical qualification claim follows.

### Implemented integrated behavior

- Sparse musical request/focus masks route through the existing scheduler. Public
  PCM queries translate S4/global/key/meter targets to overview gaps. Effective
  C S4 wrappers additionally score and refresh BPM/local/locking requests as
  overview work. Key/global-only progress remains queued, matching C. Automatic
  scheduled pull deliberately calls the internal overview selector without the
  public musical mapping. Existing detail replay priorities remain intact.
- Explicit `ResultPool::new_with_requested_features` validates C feature
  dependencies, projects unrequested payloads, and uses requested capabilities
  for confidence/dynamic/locking availability. Quality stays hidden until EOF.
  Ordinary native publication retains content-derived availability. Attachment
  rejects unrequested stages before mutation; locking validates empty ranges
  before returning Unsupported for an absent requested capability.
- Effective wrapper order is waveform → S4 → S6 → meter → key, established from
  CMake compile definitions and public traces. Clock checks occur after lag
  groups/windows, not scan initialization or commits. A frozen scan can commit
  and follow newer evidence within the same call after the last clock expired,
  provided work steps remain. Final partial scans and rejected unchanged
  ensemble attempts still retain the accepted native termination differences.
- `publication::plan_features` covers optional band/detail/default musical
  working arrays, both slots' maximum typed graph counts and retained bytes.
  Shared `owned_result::retained_size` avoids separate byte-accounting formulas.
  Sequential/sparse attachment accumulates all attached features and checks
  aggregate counts/bytes plus both slots before initializing caller arrays.
  Native S4 reserves local arrays even for a BPM-only projected capability.
  Queue/control bytes and caller capacity beyond referenced data are excluded;
  this is native planning, not C ABI offsets or allocator-class equivalence.
- Unknown-duration sequential publication plans against caller column capacity.
  EOF resolves working/result duration atomically, rolls back on exhausted-slot
  failure, and retries without corrupting retained unknown-source generations.
  Partial capacity acceptance and empty EOF are tested. Invalid floating PCM is
  now preflighted before the first Running publication as well as core mutation.
- `OwnedResult::copy_to` deep-copies trusted immutable graphs, preserving native
  capabilities, into independent typed storage after complete capacity preflight.
  The separate std `libapta-runtime` crate forbids unsafe code and integrates
  sequential/sparse processing with `ConcurrentResults`. Readers acquire Arc
  generations under a short RwLock; independent snapshots do not pin core pool
  slots. Standard allocator control blocks are explicit; caller-owned graph
  arrays and their lifetimes remain enforced by Rust. Short copies can retry
  just the mirror; committed cancellation is mirrored before returning its error.
- The std runtime also implements `HeapResult` and `HeapResults`. Complete native
  graphs, metadata (including opaque application identity), provenance and masks
  are copied into independent standard-heap arrays without unsafe code or source
  lifetime references. Copies use fallible Vec reservation and enforce aggregate
  retained *capacity* bytes/counts; control Arc/RwLock allocations are separate.
  Concurrent readers retain any number of generations independently of caller
  arrays/session/core pool. Actual sequential/sparse processing mirrors through
  the same publication lifecycle; heap limit failures retry only the mirror.
  Trusted source-bounded meter/grid exceptions are retained exactly. `view()`
  exposes a native graph; generic external conversion still has strict external
  validation, so heap ownership does not widen serialization acceptance.
- `wav_to_apta --music` advances the desktop consumer into the integrated default
  musical graph using planning/publication/serialization. Existing waveform
  behavior and create-new output protection remain. It is not a C CLI replacement.

### Reference-derived trusted snapshot boundaries

Public compiled C scheduled-source traces establish that focus-limited meter
snapshots may contain a source-bounded downbeat outside segment applicability.
Unknown-duration EOF can leave a grid's *requested* range rounded past the final
partial bin. Trusted native session validation accepts those exact values;
external builder rules remain strict, and evidence/applicability/source downbeat
bounds remain checked. No clamping, mask normalization or tolerance hides these
cases. Wire conversion/writers keep their own validation: every trusted snapshot
is not thereby promised strict-interchange acceptance. The complete desktop
container fixtures pass both native parsing and the strict C validator.

### Acceptance and evidence

`rust/tests/fixtures/musical_lifecycle_oracle.c` mutates only public C APIs.
`rust/tests/musical_publication.rs` compares 53 profiles' exact generation, state,
available/changed masks, tempo values/states, clock counts, meter coordinates,
global flags/counts and source read/release coordinates. Profiles cover S4-only
and all default stages with confidence/locking on/off; expired/resumed clocks;
retained initial exhaustion/retry; cancellation; scheduled musical focus;
known/unknown EOF; silence, near-zero and DC; long ring replacement; and changing
tempo. This is a defined matrix, not every feature combination or failure stage.

`rust/tests/scheduler_oracle.rs` compares twelve musical scenarios across
S4/local, key, global and mixed key/tempo requests, plus the preserved six
waveform scenarios. Exact request masks, ranges, priorities, progress, deadline
processing order, cancellation and overflow/EOF behavior are checked.
`rust/tests/tempo_analysis.rs` extends integrated global TEMP/GGRD/REVN bytes to
long ring replacement, 3072-beat exhaustion and eight-segment degraded output.
The shorter changing-tempo fixture establishes five-segment behavior separately.
No new numerical tolerance is used.

Native atomic aggregate preflight tests enumerate all 4096 feature masks and
exercise cumulative attachment order/byte limits, preserving sentinel working
buffers on failure. Unknown-duration publication tests cover short output,
invalid PCM, retained source identity and EOF retry. Eight safe runtime tests exercise two participating threads, caller and heap
retained generations across 16 actual PCM publications, storage/session/channel
destruction, sparse gap generations, full default musical graphs, metadata/detail/
opaque identity/provenance, count/byte limit boundaries, mirror-only retry,
source/generation conflicts and cancellation. All caller arrays go out of scope
before heap generations are inspected or moved to another thread.
The complete musical container is deep-copied and reserialized after session and
pool destruction. Existing isolated allocation counters remain separate from
the deliberately allocating std runtime tests.

Baseline evidence: `/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-music-baseline.log`.
Final integration evidence: `/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-music-combined-check.log`.
Final source-state acceptance: **123/123 C tests**, **233 ordinary Rust tests**
(including eight std runtime tests) and **35 explicitly enabled external-C groups**
in each debug/release profile. Formatting, all-target Clippy, no-default-features,
isolated allocation counters, eight waveform and nine musical WAV cases pass.
AArch64 portable no-default-features compilation passes; evidence:
`/home/shome/.local/share/libapta-audio/rust-rewrite/continuation-music-aarch64-check.log`.
`git diff --check` and knowledge notebook validation also pass.
The runner registers the new C oracle and explicitly executes ignored groups in
both debug and release. Eight waveform and nine musical WAV interchange cases
include overwrite protection and one complete desktop/C byte comparison.

### Remaining dependency gates

1. Complete musical lifecycle request combinations (including BPM-only, key-only
   and capability projection across all stages), public C traces of all-stage
   publication failure/retry, locking/revision exhaustion and integrated sparse
   musical detail replay. Existing native lock/revision failure tests are retained;
   their complete public-C lifecycle matrix is not established by these tests.
2. Extend sparse musical evidence and near-limit coordinate acceptance, ensemble
   promotion variants and optional experimental profiles selectively. Synthetic
   default-profile parity does not qualify original rejected accuracy gates,
   optional research or spent holdouts.
3. Finish dynamically growing nonbounded session workspaces/context lifetime and
   allocator callbacks/classes/C workspace layout. Native heap-owned retained
   graphs and reader lifetimes are implemented using the standard allocator. The portable two-slot pool is
   still single-threaded; the std caller/heap copy boundaries establish native
   concurrent readers, not C ABI acquire/release or custom allocator compatibility. Unknown
   duration remains constrained by explicit caller output capacity.
4. Implement the audited unsafe C API/ABI boundary, static/shared CMake/pkg-config
   packaging and frozen consumers. Complete native analyzer/inspect/validate/
   version/corpus interfaces; the musical example covers only its documented WAV
   mode. Existing C package/consumer tests validate preserved C, not a Rust ABI.
5. Establish Windows/ILP32/ESP-IDF software/platform acceptance and physical P4
   qualification. A portable AArch64 compile is not platform/hardware acceptance.
   No services, deployment or hardware were operated.

## Owning runtime, late failure ordering and desktop continuation — 2026-10-04

This continuation extends the preceding accepted checkpoint. C algorithms,
published headers, ABI and container version remain unchanged. Work used one
implementation agent and two build/test jobs.

### Integrated core and runtime

- Existing `Session`, `Analysis` and `GlobalAnalysis` accept owning array storage
  through defaulted generic storage types. Borrowed constructors/callers remain
  intact. Core remains `no_std`, allocation-free and unsafe-free; no replacement
  session implementation or self-referential owner is introduced.
- Transactional queue replacement retains FIFO order across ring wrap. Overview
  growth retains written columns, partial accumulators, queued PCM and musical
  history. Band capacity/detail coordinates are checked before replacement writes.
  `SessionSnapshot` is an opaque graph obtained only from actual processing. It
  supports trusted caller copying and session-to-wire conversion without granting
  arbitrary external inputs trusted validation exceptions. Detail/metadata use
  their existing separate interfaces.
- Safe std `GrowingSession` owns queue/output and all default musical arrays.
  Unknown duration grows overview online; known duration reserves overview up
  front. Queue/output replacement allocations and aggregate capacity-byte limits
  are preflighted before either replacement commits. All five musical arrays
  allocate before attachment. Ring/beat/segment caps preserve default C policy.
  Heap snapshots outlive every working array/writer and support Arc readers.
  Failed snapshots/context quotas preserve latest; `refresh` retries only the
  mirror, and further mutations are blocked until it succeeds. Accepted PCM and
  completed processing must be inspected after such an error.
- `RuntimeContext` serializes registration/closure, tracks owning writers and
  actual retained heap-graph capacities, and returns Busy until writers, current
  channels and acquired graphs are released. Graph leases drop after payload
  arrays. Logical close is permanent across cloned context handles. Quotas cover
  committed graph headers/arrays, not peak process memory, transient copies,
  mutable workspaces, or standard Arc/Mutex/RwLock control allocations. This is
  native context lifetime/accounting, not C allocator/layout/allocation classes.

### Public C contracts established and corrected

The lifecycle oracle now checks **75 profiles**, adding BPM-only, key-only,
BPM/global without local grids and calibrated BPM without local grids, with
clock, exhaustion, cancellation and unknown-duration variants. Local flags,
applicability and revision identities/states join the exact discrete trace.
Two late Draining profiles establish S4-only/all-stage lock publication
exhaustion, rollback, successful retry and idempotence.

BPM-only bounded publication omits the local payload but reports the S4
LOCAL_BEATGRID change bit. Unknown-duration C nonbounded publication retains the
S4-derived local grid. Explicit requested-mask publication now preserves those
measured distinctions; ordinary construction still derives native availability.
This compatibility projection compares known bounded C and unknown nonbounded C;
it is not a general known-duration C heap-mode emulation.

A new public mutation oracle establishes running locked revision exhaustion.
Applied working state survives failed acceptance publication; repeated apply
returns InvalidState. Retry publishes S4 before S6, and a retained newer reader
can exhaust S6 again after S4 succeeds. The previous native combined retry was
incorrect. Sequential and sparse publication now acknowledge musical mutation
serials only for their stage's successful publication. Waveform snapshots retain
existing detail acknowledgement, including state-only EOF. Old readers remain
immutable throughout the trace.

Unknown-duration S6 now receives resolved EOF through the same transactional
source-duration setter used by publication rollback. Its requested range matches
C's final known length. Reference-derived S4 requested-range rounding and trusted
meter exceptions remain preserved.

### Numerical backend boundary

The broader runtime fixture exposed a portable key discrepancy: uniform 120 BPM
impulses, 8 kHz, 320000 frames, amplitude 0.75 produce portable selected score
**55734** versus host C **55735**. The retained diagnostic reports exact coefficient,
chroma and candidate comparisons; no tolerance, clamping or changed fixture hides
this failure. Existing portable default behavior is preserved.

`KeyMath` is an explicit fixed numerical backend. The portable default is libm;
std owning sessions select platform f32 cosine/log/square root. The unchanged C
math oracle uses public session processing and test-only internal arithmetic
observations, then public key access. Platform coefficients, chroma and all three
encoded candidate scores compare exactly on this host. Complete owning-runtime
containers compare exactly against public C for known duration, partial unknown
EOF and changing tempo. This qualifies those host profiles, not universal
portable libm equivalence or another platform's math backend. Original accuracy,
rejected optional profiles and spent holdouts remain unchanged.

### Native outside consumer

`rust/runtime/src/bin/apta-native.rs` implements actual native analyze, inspect,
validate, version and local WAV corpus commands through owning analysis,
context lifetime and trusted serialization. Waveform and default music are
supported; strict native/C validation, all recognized section summaries,
create-new output protection, deterministic WAV ordering and retained successful
batch outputs are tested. Inputs are limited to 256 MiB. This additive command
surface is not C tool option/output parity or a replacement for fingerprinting,
metadata, JSON qualification exports and frozen privacy/corpus tooling. C remains
installed; CMake/pkg-config/static/shared ABI packaging is unchanged.

### Acceptance and evidence

Evidence root: `/home/shome/.local/share/libapta-audio/rust-rewrite/`.

- `continuation-runtime-baseline.log`: unchanged starting suite.
- `continuation-runtime-combined-check.log`: final **123/123 C tests**, **244
  ordinary Rust tests** and **40 explicitly enabled external-C groups** in each
  debug/release profile; formatting, all-target Clippy, no-default-features and
  isolated core allocation counters pass. The runner registers all new oracles.
- Eight waveform/nine musical example cases plus eight waveform/nine musical
  native CLI cases pass strict C interchange/overwrite protection. Exact complete
  runtime containers and command tests include batch failure retention and corrupt
  input rejection. Small retained artifacts: `combined/smoke-native-musical.apta`,
  `combined/smoke-musical.apta`, `combined/smoke-waveform.apta`.
- `runtime-allocation-tests.log`: isolated injection into both queue/output
  replacement allocations, both early snapshot provenance arrays and all five
  musical workspace allocations. Preflight failures commit no PCM/stages;
  snapshot failures retain committed accepted PCM and retry only the mirror.
  Standard Arc/lock control allocation failures are deliberately not injected.
- `continuation-runtime-asan-check.log`: **22 runtime tests**, including all three
  runtime external-C groups, pass AddressSanitizer with leak detection using the
  available compiler's sanitizer flag via `RUSTC_BOOTSTRAP=1`. This instruments
  native Rust/runtime tests, not the unchanged C reference or a rebuilt std.
- `continuation-runtime-aarch64-check.log`: portable no-default-features AArch64
  compilation. `continuation-runtime-key-backends.log` retains the portable
  discrepancy and exact host backend acceptance. Focused context/revision/CLI
  traces are in `runtime-context-oracle.log`, `runtime-revision-failure.log` and
  `runtime-tools-tests.log`. Diff and knowledge notebook validation pass.

### Remaining work and next executable handoff

1. Extend the all-stage publication failure matrix beyond late lock and running
   S4/S6 revision traces; integrate public C musical/detail replay evidence,
   near-limit sparse coordinates and ensemble promotion variants. Native all-stage
   sparse processing is retained, but its complete combined detail matrix is open.
2. Extend owning sessions into band/detail, sparse/pull and requested-capability
   mutation paths. Known-duration owning output is preallocated. Establish broader
   portable numerical/backend acceptance before claiming universal exact scores.
3. Implement full C context/custom allocators, allocation classes, C workspace
   layout, allocation failure ordering and concurrent ABI acquire/release. Native
   standard-heap controls remain subject to the standard allocator contract.
4. Implement/review the unsafe ABI boundary separately, static/shared
   CMake/pkg-config packaging and frozen consumers. Finish C-compatible analyzer
   options, inspection/JSON/metadata/fingerprint and frozen corpus interfaces.
5. Establish Windows/MSVC, ILP32 and ESP-IDF software acceptance plus unchanged
   original DSP accuracy and physical P4 gates. AArch64 compilation and host ASan
   are not those platform or hardware qualifications. No service, deployment or
   hardware operation occurred.

Resume from this section and the current source/checklist, inspecting Git live.
Run the final combined command with two jobs before new behavior. Preserve C and
all accepted native differences; do not infer complete replacement from counts.

## Owning waveform, detail and source continuation — 2026-10-04

This continuation adds owning waveform features, sequential sources and their
native desktop consumer. It preserves the previous lifecycle/numerical contracts;
C algorithms, public headers, ABI, format and installed product are unchanged.

### Integrated behavior

- `Session` accepts owning or borrowed band/detail storage within its existing
  generic storage architecture. `DetailCache::new` retains its borrowed API;
  `with_storage` supports owning arrays and uses exactly the reference four
  tiles even when extra storage is supplied. Core stays safe, allocator-free
  and `no_std`.
- Band storage replacement preserves accumulated partial/completed sums and
  continuous filter history, zeroing the new tail. `GrowingSession` allocates
  queue/output/band replacements before committing any of them and counts their
  actual Vec capacities together with detail and all musical workspaces.
  Allocation failure before acceptance leaves PCM, capacities and stages intact.
- Actual `SessionSnapshot` includes eager detail using fixed inline scratch for
  four tile descriptors and 256 columns. Trusted heap copies and serialization
  include that graph. Metadata ownership remains separate. Snapshot stack size
  is consequently larger, including for callers without detail enabled; embedded
  stack sizing remains part of platform qualification.
- Owning detail follows the four-tile reference eviction policy. The current
  graph holds resident runs only; older acquired graphs retain evicted data.
  Tests cover partial EOF, growth during partial overview accumulation, continued
  filter history, cache eviction, retained generations and known/unknown duration.
- `GrowingPullSession` owns a configured Created writer and `PullSource`. It
  accepts at most one block/256 frames and processes one step per call. Known
  EOF requires no extra read; unknown EOF resolves the length. WouldBlock retries;
  malformed blocks/source errors/cancellation are terminal. Every acquired block
  releases once before processing. Mirror/resource-limit errors retry the mirror
  first and drain already accepted PCM before another source read. Failed working
  allocation can rerequest the same absolute offset; this is native retry behavior,
  not C custom-allocator failure compatibility. No mutable writer escapes the
  adapter. Sources are recovered with `into_inner`.
- Owning push/pull expose cooperative clocks through core processing. Pull starts
  its deadline after read/release. Source callbacks and allocation/heap publication
  are outside the processing deadline. Musical draining does not read more PCM.
- `apta-native analyze` and `corpus` accept independently combinable `--bands`,
  `--detail` and `--music`. Detail exports resident cache tiles rather than complete
  track detail. Duplicate/unknown flags fail before creating output; create-new
  protection and retained successful corpus outputs remain in force.

### Acceptance boundary and evidence

Evidence root: `/home/shome/.local/share/libapta-audio/rust-rewrite/`.
The unchanged starting suite is `continuation-next-baseline.log`; the intermediate
integration run is `continuation-next-integration-check.log`.

- `continuation-next-combined-check.log`: **123/123 C tests**, **250 ordinary
  Rust tests and 43 explicitly enabled external-C groups** in each debug/release
  profile. Formatting, all-target Clippy, no-default-features and isolated
  allocation instrumentation pass. The existing 34 strict WAV example/CLI cases
  pass, plus two new band/detail CLI combinations checked by the C reader.
- `continuation-next-asan-check.log`: **31 runtime tests**, including six
  explicitly enabled external-C groups, pass host AddressSanitizer/leak checks.
  This uses `RUSTC_BOOTSTRAP=1 RUSTFLAGS=-Zsanitizer=address`, targeting
  `x86_64-unknown-linux-gnu`, with two build/test jobs and all runtime ignored
  groups enabled. It does not instrument the C reference or rebuild std.
- `continuation-next-aarch64-check.log`: portable `libapta --lib
  --no-default-features --target aarch64-unknown-linux-gnu` compilation passes.
- `git diff --check` and knowledge notebook validation pass. Earlier evidence
  remains preserved. The failed new silence assertion is retained in the first
  final-run attempt log; the complete runner was rerun after correcting it.

Existing unchanged public C band/detail oracles are reused by runtime ignored
tests and enabled in both profiles by `rust/check.py`. Known/unknown growing
bands compare every quantized column field exactly against both C publication
profiles; the documented bounded-C missing band capability remains unchanged.
Eager detail compares exact public C tile coordinates, states and columns before
and after EOF. Two new all-feature CLI outputs pass the strict C reader, including
music with bands/detail. These are content/interchange comparisons, not C heap
intermediate-generation or custom-allocator equivalence.

The isolated allocation test injects failure into each of queue/output/band growth
and band/detail attachment, in addition to previous snapshot/music injections.
Owning pull tests verify committed-snapshot retry without rereading/releasing PCM,
terminal malformed blocks/cancellation, WouldBlock, known/unknown EOF and no reads
while draining. Clocked owning processing compares core callback counts and exact
processed columns, including mirror failure without repeated processing. Silence
intentionally produces no selected key; a mistaken new test expectation was fixed
without changing its signal or algorithm (`continuation-next-combined-attempt1.log`).

### Remaining dependency gates

Continue with public C all-stage failure/replay and capability/mutation matrices,
near-limit sparse coordinates and ensemble variants. Owning sparse scheduling,
requested-capability projection and musical mutation APIs remain open. Owning
sequential source acceptance does not qualify scheduled sparse pull or C callback
ABI. Broader portable/backend numerical qualification remains open: the portable
55734 versus host-C 55735 selected-key score remains explicitly unresolved.

Full C context/custom allocator classes, workspace layout/failure ordering,
concurrent ABI acquire/release, separately reviewed unsafe boundary, CMake/pkg-config
static/shared packaging and frozen consumers remain open. Native tool options are
additive; complete C options/JSON/metadata/fingerprint and frozen corpus interfaces
remain open. Windows/MSVC, ILP32, ESP-IDF, original accuracy and physical P4 gates
remain separate. No deployment, host-service change or hardware operation occurred.

## Owning sparse scheduling, replay and mutation continuation — 2026-10-04

This continuation extends the owning waveform/source handoff above. C algorithms,
headers, ABI and container format remain unchanged. All work used one agent and
two build/test jobs. The native implementation remains additive.

### Integrated behavior

- `SparseSession` accepts generic borrowed or owning arrays through
  `SparseStorage`/`with_storage`; `Workspace` and `new` preserve the borrowed API.
  `Scheduler::with_storage` similarly owns or borrows up to sixteen slots.
  Portable core remains `no_std`, allocator-free and unsafe-free. Generic storage
  uses the same processing, priority/deadline/FIFO/aging, protection and replay
  implementations; no second sparse engine was introduced.
- `SparseSession::snapshot_graph` produces trusted actual sparse overview,
  resident detail and musical graphs, using the existing inline detail scratch.
  Sequential and sparse snapshots preserve their different overview spans.
  The earlier snapshot-stack/embedded qualification boundary remains open.
- `OwnedSparseSession` owns known-duration sparse storage, scheduling, bands,
  four-tile detail and default music. Initial allocation and feature attachment
  preflight minimum and actual Vec-capacity bytes. Queue nodes, range slots and
  request slots are fixed configured capacities, not dynamically grown tables.
  Limit/backpressure behavior remains explicit. RuntimeContext accounts for the
  writer and committed retained graphs; resource leases still drop last.
- Owning sparse processing supports focus/requests, cancellation, cooperative
  clocks and shared waveform/S4/S6/meter/key budgets. Immutable retained results
  survive processing and writer destruction. Mirror failure can follow committed
  PCM/detail/music; it blocks further mutations until mirror-only refresh succeeds.
  Scheduler progress is committed with native work, before heap mirroring. This
  is not C's intermediate bounded-slot generation/failure schedule.
- Detail replay preserves overview columns, band history, musical evidence and
  processed-frame counts. Old results preserve evicted tiles. `seed_from_result`
  copies only validated overview evidence while Created, after feature attachment;
  it restores no detail, band history, music, provenance or generation. Seed itself
  publishes nothing. Native writers have no fingerprint; required identity fails.
- `OwnedScheduledPullSession` drains accepted work and retries mirrors before
  reading. It performs at most one read of up to 4096 frames per call, bounded by
  the input budget. Acquired blocks release exactly once before processing and
  timing. WouldBlock is retryable; source errors, malformed blocks and premature
  EOF are terminal. Reported source length must match the configured known length.
  Automatic reads preserve the internal overview selector, while public demand
  exposes detail replay. A satisfied selected target can finish with other holes.
- Both owning writers and pull adapters expose tempo focus, grid locking and
  revision acceptance. Failed lock publication restores the working lock;
  idempotent locks publish nothing. Failed revision publication retains Applied
  state, blocks other mutations, and retries only the mirror. C's separate S4/S6
  intermediate retries remain covered by the existing bounded-publication path.
- Requested-capability projection is configured before feature attachment and
  shares payload/capability rules with ResultPool. Default music may attach a
  superset of stages; output is projected and dynamic S6 follows the requested
  bit. Unknown-origin BPM retains its derived local grid even after resolving EOF.
  Ordinary native content-derived masks remain unchanged.

### C-derived boundaries and evidence

The requested projection profile is **bounded known-duration C**, and
**nonbounded initially unknown C**, as in the preceding lifecycle acceptance.
A new attempt against nonbounded *known* BPM-only C exposed its extra derived
LGRD, preserved in `continuation-sparse-projection-oracle.log`. The explicit
profile comparison uses bounded known C and passes without dropping/normalizing
wire sections. Native projection does not claim nonbounded-known equivalence.
`continuation-sparse-projection-profile-check.log` compares eight complete wire
containers across four masks and known/unknown duration. Payloads and bytes are
exact; no numerical tolerance was added.

- The lifecycle oracle now covers **83 profiles**, adding eight EOF drain profiles
  that retain the current result at each call and force successive stage
  publication failures across base/all and projected feature combinations.
  Masks, generations, state and musical coordinates match public C exactly.
  Focused evidence: `continuation-sparse-failure-matrix.log`.
- `continuation-sparse-oracle-check.log` compares sparse eager detail before/after
  partial EOF and one integrated all-stage/bands/detail-replay container exactly
  against public C mutations. This extends replay content acceptance; it does
  not prove every bounded musical/detail intermediate-generation combination.
- `continuation-sparse-source-oracle.log` compares five owning scheduled-source
  scenarios against C: focus movement, WouldBlock/short blocks, queue draining,
  explicit requests and partial selected-range completion. Every callback count,
  offset, requested size, status, available mask, span and quantized column is
  exact. Native heap generation and changed-mask identities are excluded explicitly.
- `continuation-sparse-coordinate-check.log` adds near-u32/u64-limit public
  ranges, deadlines, request IDs and invalid PCM coordinates. This is validation
  and clipping evidence on a small source, not huge-workspace qualification.
- Isolated allocation injection covers all seven sparse working-array allocations,
  initial provenance allocations, five musical attachments, bands and detail.
  Failures leave preflight state intact. Native tests also cover context quota
  mirror failure, retained threaded readers, source mirror retries, lock rollback,
  revision acceptance, cancellation, fixed queue/range exhaustion and seed/resume.
- Optional C profiles were inspected selectively through CMake definitions and
  the effective wrapper renaming. Default cache experiments remain OFF; no
  experimental onset/key/meter profile or original DSP accuracy gate is qualified.

All evidence below is under
`/home/shome/.local/share/libapta-audio/rust-rewrite/`:

- `continuation-sparse-baseline.log`: unchanged combined baseline.
- `continuation-sparse-integration-check.log`: passing intermediate combined run.
- `continuation-sparse-combined-check.log`: **123/123 C tests**, **262 ordinary
  Rust tests and 47 explicitly enabled external-C groups** in each debug/release
  profile. All 34 existing strict WAV cases and two band/detail CLI combinations
  pass. Formatting, all-target Clippy, no-default-features and isolated allocation
  instrumentation pass. `git diff --check` and notebook validation also pass.
- `continuation-sparse-asan-check.log`: **47 runtime tests**, including **10
  external-C groups**, pass host AddressSanitizer/leak checks, with `RUSTC_BOOTSTRAP=1`,
  `RUSTFLAGS=-Zsanitizer=address` and x86_64 target. C/std are not instrumented.
- `continuation-sparse-aarch64-check.log`: portable core/no-default-features compile.
- `continuation-sparse-ilp32-compile.log` and `continuation-sparse-msvc-compile.log`:
  all workspace targets compile for i686 Linux and x86_64 Windows/MSVC. These
  `cargo check` runs do not link executables, execute tests or qualify the C ABI.

### Remaining dependency gates

Continue the public C failure/mutation/replay matrix beyond these fixtures,
ensemble-promotion variants, long-coordinate capacity and optional-profile
qualification. Sparse owning tables currently have fixed capacities; unknown
sparse duration, dynamic range/node growth and fingerprinted source identity are
not implemented. Broader cancellation/resource races and C source callbacks remain.

Full C custom allocators, allocation classes, workspace layout/failure ordering,
concurrent C acquire/release, separately reviewed unsafe ABI, static/shared
CMake/pkg-config packaging and frozen consumers remain open. Native tool options,
JSON, metadata/fingerprint and frozen corpus interfaces remain incomplete.
Windows/MSVC and ILP32 execution/linking, ESP-IDF Rust software integration and
embedded snapshot-stack sizing remain open despite cross-compilation. Original
DSP accuracy and physical P4 qualification remain separate. Portable libm's
selected-key score **55734 versus host C 55735** is still unresolved; the explicit
std KeyMath backend matches accepted host fixtures only. No deployment, service
change or hardware operation occurred.

## Sparse capacity, source identity and consumer continuation — 2026-10-04

This continuation preserves the preceding sparse/runtime/music contracts. C
algorithms, public headers, ABI and container format are unchanged. Work used
one implementation agent with two build/test jobs. The starting checkout was
verified clean at the supplied published checkpoint before the combined baseline.

### Integrated behavior

- `SparseSession::replace_pending_storage` transactionally replaces caller-owned
  or owning range/node/PCM arrays in the existing core engine. Dimensions are
  checked before copying; occupied node indices, partial processing positions,
  serials and PCM stay intact, and new nodes start empty. Core stays safe,
  allocator-free and `no_std`.
- `OwnedSparseSession::reserve_pending` explicitly grows those arrays while
  Created/Running. It preserves default fixed-capacity push backpressure until
  the caller reserves more. All three replacements allocate before commit;
  minimum and actual Vec-capacity bytes are checked against the aggregate
  working limit. It does not shrink, publish, mutate scheduler progress, or grow
  request slots. Transient copies are outside the committed working-byte limit.
  A dirty mirror still blocks reservation and other mutations.
- Scheduled pull exposes the same reservation. A zero accepted block now reports
  retryable BufferTooSmall instead of silent zero-progress success. The block
  releases once; no source failure is recorded. Reservation permits retry at the
  same unaccepted offset. Accepted work/mirror retries still precede new reads.
- Validated `session::SourceIdentity` represents absent, application-opaque or
  SHA-256 source-object identity. Core sessions configure it before input/seed;
  owning writers and RuntimeContext accept it at construction, before publishing
  the initial immutable graph. Identity is fixed for an owning writer, survives
  unknown EOF, and travels through trusted snapshots, retained heap graphs and
  wire output. The host supplies bytes; no hashing or digest verification occurs.
- Owning seed now enforces the C identity policy: present identities must match
  kind and all 32 bytes; required identity rejects either missing side. A missing
  identity is otherwise permitted. Seed remains overview-only, Created-only,
  transactional, and does not publish or import provenance/music/detail/history.
- `apta-native analyze` accepts one `--source-identity=opaque:HEX` or
  `--source-identity=sha256:HEX` (64 hexadecimal digits), and inspect displays it.
  Invalid/duplicate flags fail before output creation. Corpus rejects this
  per-file option. Existing output-preservation and feature-combination rules
  remain intact. Automatic hashing, metadata and complete C tool parity remain open.

### Exact reference and failure evidence

- `source_identity_oracle.c` uses actual public C processing to create checkpoints,
  then seeds and resumes another writer. The runtime matrix covers 72 combinations
  of known/unknown checkpoint duration, absent/opaque/SHA-256 identities, equal/
  unequal bytes and required/optional policy. Statuses and successful complete
  containers compare exactly. Native intermediate heap generations are not C
  bounded-slot generations and are excluded; wire output is not normalized.
- `sparse_capacity_oracle.c` processes 63 and 4,096 disjoint fragments, then fills
  every hole. The larger case processes 524,288 frames, grows through the default
  4,096-range boundary to 4,097 slots, merges to one range and compares the complete
  final container exactly with public nonbounded C. This is real capacity/work
  evidence, not near-u64 coordinate validation or maximum-address-space acceptance.
- Eight variable-tempo lifecycle profiles extend the existing exact public C
  generation/capability matrix to 91 profiles: projections, retained slots,
  cooperative timing, unknown EOF and all-stage drain exhaustion. These exercise
  ensemble proposal/lifecycle combinations; they do not claim every possible
  promotion signal or original tempo accuracy qualification.
- Allocation injection fails each of the three pending-array replacements before
  commit, then retries with partially processed PCM. Native tests compare the
  complete all-stage/band/detail output with a preallocated writer, exercise
  fragmented backpressure, no-op/overflow/terminal reservations and pull recovery.
  Identity survives unknown pull EOF and retained results. Repeated synchronized
  sparse creation/context-close races verify registration and resource release.
  These are native std concurrency/resource contracts, not C callback/ABI ones.

Release integration exposed a one-bit coefficient discrepancy in the existing
std KeyMath test after code-layout changes (coefficient 27: -0.74939865 versus
C -0.7493987). The configured callback was eligible for LLVM constant folding.
`KeyAnalysis::new_with_math` now keeps callback dispatch opaque at construction,
so the selected runtime backend performs the operation. No coefficient, score,
fixture or tolerance was changed. The focused release audit matches raw C
coefficients/chroma/scores exactly and still reports portable scores
[55734, 55374, 54150] versus C [55735, 55374, 54150]. This is host/compiler fixture
evidence, not a universal floating-point guarantee.

Evidence root: `/home/shome/.local/share/libapta-audio/rust-rewrite/`.

- `continuation-owning-next-baseline-20261004T171443.log`: unchanged passing
  combined baseline, before behavior edits.
- `continuation-owning-next-combined-check.log`: **123/123 C tests**, **269 ordinary
  Rust tests and 49 explicitly enabled external-C groups** in each debug/release
  profile. All 34 runner WAV example/CLI cases and the two all-feature CLI cases
  pass strict C reading. The existing two CLI export tests additionally carry
  supplied SHA-256 identities. Formatting, all-target Clippy, no-default-features
  and isolated allocation counters pass. Borrowed sparse replacement and identity
  setup/processing/snapshot add zero allocations to the core instrumentation.
- `continuation-owning-next-asan-check.log`: **56 runtime tests**, including
  **12 external-C groups**, pass host AddressSanitizer/leak checking. Uses
  `RUSTC_BOOTSTRAP=1 RUSTFLAGS=-Zsanitizer=address ASAN_OPTIONS=detect_leaks=1`
  and the x86_64 Linux target; C and std are not rebuilt with instrumentation.
- `continuation-owning-capacity-check.log`, `continuation-owning-ensemble-check.log`,
  `continuation-owning-pull-growth-check.log` and
  `continuation-owning-key-dispatch-check.log` retain focused passing evidence.
  The earlier `continuation-owning-identity-check.log` covers 36 known-duration
  cases; the final combined run covers all 72. Growth allocation and complete
  output comparisons also pass in the final combined run.
- `continuation-owning-next-integration-check.log` and `...integration-check2.log`
  deliberately preserve the release-only coefficient failure before the callback
  dispatch correction. Earlier compile/test attempts remain preserved too.
- `continuation-owning-next-aarch64-check.log`: portable core/no-default-features
  compilation. `continuation-owning-next-ilp32-compile.log` and
  `continuation-owning-next-msvc-compile.log`: all-target workspace compilation.
  These are compilation evidence, not linking or execution.

Actual platform linking was attempted, without changing the host:

- `cc -m32 -x c -o /home/shome/.local/share/libapta-audio/rust-rewrite/ilp32-link-probe -`
  with stdin `int main(void) { return 0; }` fails because Scrt1.o, crti.o and
  32-bit libgcc are missing (`continuation-owning-ilp32-link-probe.log`). Remedy:
  a provisioned 32-bit libc/GCC multilib toolchain, then actual Rust/C execution.
- `cargo build -p libapta-runtime --bin apta-native --target x86_64-pc-windows-msvc
  --locked` fails because `link.exe` is absent
  (`continuation-owning-msvc-link-attempt.log`). Remedy: a usable MSVC linker and
  Windows SDK/import libraries in a Windows build/test environment, followed by
  actual executable acceptance. Installed Wine alone does not supply that toolchain.

`git diff --check` and the shared knowledge notebook validator pass. Source
handoffs: [runtime sparse owner](../../rust/runtime/src/owned_sparse.rs),
[source identity tests](../../rust/runtime/tests/source_identity.rs),
[capacity oracle](../../rust/tests/fixtures/sparse_capacity_oracle.c), and
[native usage](../../rust/README.md#source-identity-and-explicit-sparse-growth-acceptance).

### Remaining dependency gates

Continue broader all-stage failure/replay/capability and ensemble-promotion
matrices. Explicit range/node reservation is implemented; automatic growth policy,
fixed request-table expansion and unknown sparse duration remain separate work.
Fingerprint transport and seed identity are implemented; automatic source hashing
and metadata/tool parity remain open. No maximum-duration sparse heap or embedded
stack qualification follows from the 4,096-fragment fixture.

Full C custom allocation classes/layout/failure ordering, concurrent C ownership,
separately reviewed unsafe ABI, CMake/pkg-config static/shared packaging and frozen
consumers remain open. Platform linking/execution, Rust ESP-IDF integration and
snapshot stack sizing remain separate gates. Portable key score **55734 versus
host C 55735** remains unresolved; explicit std KeyMath matches accepted host
fixtures only. Original DSP accuracy and physical P4 qualification are unchanged.
No deployment, host-service change or hardware operation occurred.

## Publication retry, numerical boundary and desktop/platform continuation — 2026-10-04

One implementation agent, two build/test jobs. The clean supplied checkpoint was
verified live before the dated combined baseline. C algorithms, public headers,
ABI, container format and the portable backend remain unchanged.

### Integrated behavior and exact contracts

- Bounded sequential and sparse publication now retries musical failures in their
  own stages. Previously a failed key publication could consume the newly free
  slot before S4 retried an accepted revision. The public-C regression reproduced
  generation 130 with native changed mask 512 versus C 280. Both wrappers now
  match the entire trace. Fresh waveform/detail publications also clear unrelated
  pending musical mask bits; the unacknowledged stage serial remains retryable.
  Four new reference traces cover both wrappers with all musical stages, with
  and without detail. Retained wire graphs stay immutable, revision acceptance
  survives failed publication, and owning mirror-only retry is unchanged.
- The new public allocation oracle records each allocation's size/alignment/class
  and exhaustively injects failure at all 49 allocation calls in its successful
  all-feature lifecycle. Calls 11, 12 and 24 are recoverable in that fixture and
  still reach END_OF_INPUT; the other 46 return OUT_OF_MEMORY. Every case releases
  all allocations. The class union is LARGE|PERSISTENT, not a universal promise
  that other profiles never request FAST/TEMPORARY/DMA. Invalid allocator pairs
  fail before callbacks. The x86_64 workspace profile reports minimum 591392,
  recommended 628370, alignment 16; minimum-minus-one fails before allocation,
  exact minimum creates successfully. These are measured C layouts, not Rust
  layouts. A synchronized reader acquires across 128 publications with a custom
  allocator, checks immutable/monotonic generations and releases before session
  destruction. An independently retained result is released on another thread
  after session destruction; context destruction stays Busy until release.
- The initially-unknown public-C sparse oracle establishes out-of-order push,
  complete versus gapped EOF, rejection below the highest accepted offset,
  idempotent repeated EOF, conflicting changed EOF and initial-result retention.
  Bounded-result-slot construction rejects unknown duration. The two final
  containers match the existing known-duration native owning sparse engine
  byte-for-byte. **Native unknown sparse construction/growth/scheduling and its
  intermediate publications remain unimplemented**; final overview equivalence
  does not establish those contracts or musical unknown-origin equivalence.
- Native `--hash-source` computes SHA-256 over the exact byte buffer analyzed,
  including RIFF headers/chunks. Hashing is opt-in, conflicts with supplied
  identity and works per file in corpus. `verify-source` requires SHA-256 identity
  and rejects absent/opaque/mismatching objects. No implicit verification is added
  to host-supplied identity. RustCrypto `sha2` is confined to the std runtime;
  portable core dependencies and allocator/unsafe prohibitions are unchanged.
- `--metadata-cbor=FILE` accepts at most 8192 bytes of canonical CBOR containing
  the seven supported typed META fields. Re-encoding must reproduce the input,
  so unknown fields cannot silently disappear. Validation precedes analysis and
  output creation. Metadata is export-only, not live-session mutation; corpus
  rejects the per-file option. All-feature/hash/metadata exports pass strict C
  reading. `inspect --json` emits schema version 1 with exact numeric source,
  feature/section, overview/detail, tempo and selected-key/candidate fields.
  Numeric FourCC byte arrays avoid escaping untrusted section names. This summary
  is not a frozen corpus interface or a full graph export.

### Portable numerical gate: diagnosed, not corrected

The unchanged public C key fixture still uses 8000 Hz, 320000 frames, uniform
120 BPM impulses of amplitude 0.75. The extended oracle returns coefficients plus
1250 snapshots (every 256 source frames) of both Goertzel arrays and chroma.
Eight combinations isolate runtime/portable cosine, logarithm and square root.
Debug and release establish:

- Earliest coefficient divergence is index 27, argument bits `3ffa3924`:
  portable `bf3fd897`, host C `bf3fd898`. The existing opaque callback dispatch
  remains necessary to prevent the separate release constant-folding discrepancy.
- Portable state first differs in the sampled frame-256 Goertzel trace; chroma
  first differs at sampled frame 8192 (after the first 8000-frame window).
- Host cosine alone removes all sampled Goertzel differences and restores the
  selected quantized score, but portable log still leaves a one-bit chroma
  difference. Host cosine+log makes every sampled intermediate bit-identical;
  changing sqrt alone has no effect on this fixture.
- Final score bits are portable `3f59b759`, host `3f59b75b`. The actual
  `score*65535+0.5` values are 55734.996 and 55735.004, producing selected scores
  55734 and 55735. Remaining candidate scores are 55374 and 54150.
- `python3 rust/tests/fixtures/key_rounding.py` independently evaluates cosine
  with 90-digit Decimal arithmetic and 100 Taylor terms. At that argument the
  portable coefficient is the nearer float32 value (absolute errors about
  2.90714e-8 versus 3.05333e-8). Runtime host `cosf` selects the other neighbor.
  Thus treating the host value as a portable accuracy correction would be wrong;
  universal portable/platform-libm identity is not established. No output
  normalization, special-case coefficient, tolerance change or backend replacement.

Run the compiled audit after the combined runner builds its oracle:

```bash
export CARGO_TARGET_DIR=/home/shome/.local/share/libapta-audio/rust-rewrite/combined/cargo-target
export CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2
export APTA_C_KEY_MATH_ORACLE=/home/shome/.local/share/libapta-audio/rust-rewrite/combined/key-math-oracle
cargo test -p libapta --lib trace_portable -- --ignored --nocapture
cargo test -p libapta --release --lib trace_portable -- --ignored --nocapture
```

### Platform evidence and prerequisites

The missing ILP32 startup/libgcc prerequisite was resolved without privileged
installation or host changes. Ubuntu packages were downloaded and extracted under
`/home/shome/.local/share/libapta-audio/rust-rewrite/ilp32-toolchain/`:
`libc6-i386`, `libc6-dev-i386`, `lib32gcc-s1`, `lib32gcc-13-dev`, `libc6-dev`,
`linux-libc-dev`, `lib32stdc++6`, `lib32stdc++-13-dev`. Local `cc-i686`/`cxx-i686`
wrappers use that sysroot/startup/library path and explicit local ELF interpreter
and rpath. They do not install files into `/lib` or change loader services.

Default `-m32` C links and executes its 121-test configuration; ordinary Rust
binaries also link and execute. However default GCC x87 excess precision differs
from Rust's SSE arithmetic: the key oracle already differs at coefficient 4.
That default-profile parity failure is preserved. A separate C build under
`c-ilp32-sse2`, with `-msse2 -mfpmath=sse` for both C and C++, tests the same
arithmetic profile as Rust and enables examples for the 123-test configuration.
It does not silently replace or qualify the default x87 profile.

Reproduction scripts and all generated binaries stay in the evidence root:
`run-ilp32-20261004T154451Z.py` (default-profile failure) and
`run-ilp32-sse2-20261004T154451Z.py` (explicit SSE2 profile). For native checks:

```bash
export CARGO_TARGET_I686_UNKNOWN_LINUX_GNU_LINKER=/home/shome/.local/share/libapta-audio/rust-rewrite/ilp32-toolchain/cc-i686
cargo test --workspace --target i686-unknown-linux-gnu --locked
cargo test --workspace --target i686-unknown-linux-gnu --release --locked
```

Rust's bundled `rust-lld` removes the missing-linker obstacle for MSVC, but actual
linking still fails on absent Windows SDK import libraries: `kernel32.lib`,
`ntdll.lib`, `userenv.lib`, `ws2_32.lib`, `dbghelp.lib`. The smallest remaining
remedy is a provisioned Windows SDK/MSVC build-and-execution environment. The
existing Windows CI job now runs native Rust release tests when that workflow
runs; adding the step is not evidence that it has executed. No Windows acceptance
is claimed from `cargo check` or Wine availability.

The RV32IMAF-C release diagnostic measures `SessionSnapshot` at **3768 bytes**
and LLVM reports **3456 bytes** for the probe's snapshot function stack frame.
This excludes caller result placement, nested calls, interrupts and RTOS use; it
is not a safe task-stack recommendation. The probe source/object and reproducible
`run-diagnostics-fixed-20261004T154451Z.py` stay in the evidence directory.
No ESP-IDF Rust toolchain/integration or complete embedded snapshot-stack
qualification was established. Existing C ESP-IDF support is not a Rust firmware artifact.
Physical P4 operation, deployment and host-service changes were not performed.

### Verification and remaining work

All evidence is under `/home/shome/.local/share/libapta-audio/rust-rewrite/`.
The dated `continuation-deep-*20261004T154451Z.log` files retain the baseline,
failed probes, exact arithmetic audit, integration passes and final checks.
- `continuation-deep-baseline-20261004T154451Z.log`: combined baseline before edits.
- `continuation-deep-final-20261004T154451Z.log`: **123 C tests, 271 ordinary
  Rust tests and 55 external-C groups per debug/release profile**. All 34 runner
  WAV interchange cases and two all-feature CLI cases pass; the latter now include
  computed SHA-256 and META. JSON is parsed with Python's JSON reader. Formatting,
  Clippy, no-default-features and isolated allocation instrumentation pass.
- `continuation-deep-asan-runtime-20261004T154451Z.log`: **59 runtime tests**,
  including **13 external-C groups**, pass AddressSanitizer/leak checks.
- `continuation-deep-asan-core-20261004T154451Z.log`: **34 focused core tests**
  (library numerical tests, musical publication and reference contracts) pass
  AddressSanitizer/leak checks. Rust uses `RUSTC_BOOTSTRAP=1`,
  `RUSTFLAGS=-Zsanitizer=address`, x86_64 target and `ASAN_OPTIONS=detect_leaks=1`.
  These logs do not imply that the external C oracle archive or std was instrumented.
- `continuation-deep-{aarch64,ilp32-compile,msvc-compile,riscv-compile}-20261004T154451Z.log`:
  required AArch64/no-default-features and i686/MSVC all-target compilation, plus
  portable RV32IMAF-C compilation. None substitutes for platform execution.
- `continuation-deep-ilp32-final-20261004T154451Z.log`: final-source **271 ordinary
  Rust tests and 55 external-C groups in both debug/release**, linked/executed as
  i686 binaries against the separately compiled SSE2 C oracle archive. Its C suite
  passes **123/123** (`continuation-deep-ilp32-sse2-tests-20261004T154451Z.log`).
  The default x87 failure remains in `continuation-deep-ilp32-parity-20261004T154451Z.log`;
  SSE2 success is not default-x87 parity.
- `continuation-deep-detail-retry2-20261004T154451Z.log`: all ten focused musical
  tests pass, including the original 91 lifecycle profiles and four new retry
  traces. Final combined verification reruns 72 source/seed combinations and the
  exact 4096-fragment/524288-frame capacity case in both profiles.
- `continuation-deep-c-oracle-sanitizers2-20261004T154451Z.log`: both new C oracles
  pass with the GCC ASan/UBSan reference archive, including all 49 injected
  failures, concurrent custom allocation and both unknown sparse cases.
- `continuation-deep-riscv-stack2-20261004T154451Z.log`: final release-object
  layout and LLVM stack-size diagnostic described above. The first diagnostic's
  section-name extraction warning is preserved; the corrected script extracts
  the actual `SNAPSHOT_BYTES` section and reproduces the measurement.
- `continuation-deep-workflow-pins-20261004T154451Z.log`: the five previously
  documented unpinned actions in three unchanged research workflows remain; no
  new action dependency was added. Notebook validation and `git diff --check` pass.

Continue native unknown-duration sparse ownership only after extending the new
public reference contract through growth, scheduling, seeding and music. Extend
custom allocation coverage into memory budgets, reallocation callbacks, static
workspace processing and source failure ordering before implementing a separately
reviewed unsafe C boundary. The reference-only allocation tests do not establish
native custom allocator, C ownership or ABI parity. Complete C ABI/static/shared
packaging and frozen consumers remain open; keep the installed C product intact.
Further ensemble/profile coverage, automatic capacity policy/request-table growth,
live owning metadata, full JSON/corpus interfaces, platform execution and embedded
stack work remain independent engineering tasks. Original DSP accuracy gates and
physical hardware qualification remain separate from rewrite parity.

## Native Rust consumer integration — 2026-10-04

Native consumers now take priority over legacy ABI emulation. Pajoniiir M1 uses a
pinned direct Cargo dependency on the allocator-free, unsafe-free `no_std` core;
its adapter and product policies remain in Pajoniiir. The desktop `std` runtime,
C allocator/layout/handle emulation, C packaging and ESP-IDF are not prerequisites
for this consumer. C compatibility remains a separate unfinished workstream;
no C implementation, public header, ABI or container format changed.

### Portable API and consumer behavior

`GridSegment::beat_at` offers bounded, checked authoritative beat lookup without
an expanded allocation. It skips phase-continuity anchors before applicability,
checks ordinal/coordinate overflow and rejects inconsistent declared coverage.
It delegates position arithmetic to the existing reference-Q32 helper and does
not resolve hybrid authority. `FractionalFrame::rounded_milliseconds` rounds the
full Q32 coordinate once with the actual sample rate, nearest/ties upward, into a
checked u64. Product-specific u32 coordinates remain the consumer's responsibility.
Five exact integer tests cover rates, half ties, large widths, overflow, context
anchors and inconsistent counts. No DSP coefficients/backend/selection changed.

The isolated `pajoniiir-apta-adapter` uses the existing Libapta session engine and
caller-provided conversion storage. A deterministic 8 kHz/320000-frame fixture
runs in 256-frame/one-step processing budgets, produces 80 beats and BPM x100
12000, then exercises the existing Deck Beat Jump and Sync controls. Phase comes
from the actual meter downbeat, not ordinal-zero or assumed 4/4. Preflight errors
preserve caller output. Retained conversions survive destruction of the original
session; two distinct banks allow staging without mutating a pinned generation.
Generation narrowing rejects overflow/zero. Stopped-boundary upgrades require
matching source identity/geometry, provider and lineage and a newer generation.

Further integrated portions include exact live/local-cache beat comparison,
required cache source identity and caller parse limits, whole-track waveform
conversion into the existing RGB565 renderer, and a host WAV-to-analysis/PPM
example. Missing/non-final grid or meter exposes tempo only; missing tempo stays
zero. Unsupported sparse coverage, explicit ordinal gaps, hybrid authority and
multiple segments fail explicitly. Cache/native provider changes establish a new
pin rather than treating cache-assigned generations as native session identity.
Key and confidence are not added to a neutral model with no demonstrated consumer.

Pajoniiir's existing ADR-006/M1R-P1-001 production gates are preserved. Neither its
firmware nor Slint simulator selects this experimental provider. Host tests call
the actual domain/raster consumers; the host example is not the production media
worker. See the consumer's adapter README and architecture for its acceptance.

### Preserved contracts and remaining engineering

The combined reference suite continues to cover stage ordering, failed publication
retry, reservation rollback/partial nodes, source release/recovery, cancellation,
immutable retention and source/seed identity. Integration required no changes to
those processing contracts. Unknown-duration sparse ownership still needs its
own growth/scheduling/seeding/music extension against the existing C EOF probes;
known-duration acceptance does not close that work.

Remaining native work includes production worker/media integration and generation
ownership, global/hybrid/cache authority and sparse/detail viewport contracts,
fuller key/confidence consumers where needed, caller storage budgeting/placement,
and complete embedded stack/timing qualification. Explicit core/raster storage is
not proof of internal SRAM/PSRAM placement or DMA/cache safety. Cross-compilation
is not target execution; no hardware was operated or firmware deployed.

Deferred C work remains exact custom allocator classes/order/reallocation,
workspace/handle layout and ownership, separately reviewed unsafe ABI exports,
static/shared/CMake/pkg-config packaging and frozen C consumers. Windows execution
still requires a suitable SDK/import-library and execution environment. Default
i686 x87 remains a distinct numerical profile; SSE2 acceptance does not qualify it.

The portable key 55734 versus host C 55735 boundary remains unchanged. No rounding
patch, hidden math-backend switch, fixture/tolerance change or accuracy claim.
Original musical/DSP accuracy gates and physical P4 release qualification remain
independent of all native integration evidence.

### Libapta verification for this continuation

Fresh evidence lives in `/home/shome/.local/share/libapta-audio/rust-rewrite/`.
No earlier logs were overwritten. `CARGO_BUILD_JOBS=2` and `RUST_TEST_THREADS=2`
were used with the shared external target directory and one implementation agent.

- `native-consumer-baseline-20261004T165758Z.log`: required combined baseline
  before behavior/API work, including 123 C tests and the prior 271/55 Rust matrix.
- `native-consumer-final2-20261004T172109Z.log`: final source passes **123 C tests,
  276 ordinary Rust tests and 55 external-C groups in each debug/release profile**;
  **34 WAV interchange cases and two all-feature CLI cases**, allocation
  instrumentation, formatting, Clippy and no-default-features pass. This rerun
  includes the context-anchor correction after the first integration checkpoint.
  Musical lifecycle/retry, 72 identity/seed combinations and the exact
  4096-fragment/524288-frame capacity comparison are rerun, not assumed.
- `native-consumer-asan-runtime-20261004T171249Z.log`: **59 runtime tests**,
  including **13 external-C groups**, pass ASan/leak checking.
- `native-consumer-asan-core-20261004T171249Z.log`: **39 focused core tests** pass
  ASan/leak checking, including all five final coordinate tests. External C
  binaries in these Rust runs are separately compiled reference binaries;
  instrumenting Rust does not imply instrumented C/std.
- `native-consumer-ilp32-final-20261004T171249Z.log`: actual i686 SSE2 execution
  passes the same **276 ordinary / 55 external-C** debug/release matrix.
  `native-consumer-ilp32-c-*` reruns **123 C tests** for that explicit SSE2 profile.
- `native-consumer-c-oracle-sanitizers2-20261004T171249Z.log`: allocation/failure/
  concurrent-retention and both unknown sparse EOF probes pass against the
  ASan/UBSan C archive. These remain reference contracts, not implemented C ABI.
- `native-consumer-portable-final-*` reruns AArch64/core, i686/MSVC all-target and
  RV32/core compilation after the final helper changes.
- `native-consumer-riscv-stack2-20261004T171249Z.log` reruns the release snapshot
  probe: **3768-byte object / 3456-byte function frame**, still excluding callers,
  nested calls and interrupt/runtime costs. It is not a task-stack recommendation.

The reproducible extra/platform scripts are retained alongside these logs with
stamp `20261004T171249Z`. Consumer evidence is separately owned under
`/home/shome/.local/share/Pajoniiir-M1/apta-evidence/`; its verification script,
fixture, rendered artifact and adapter README carry that scope's exact acceptance.


## Native consumer worker and extended views — 2026-10-04

This continuation extends the owning Pajoniiir adapter without changing Libapta
algorithms, core APIs, C source/headers/ABI or container bytes. The consumer keeps
its immutable Cargo pin to the previously published portable source revision;
this library checkpoint changes documentation only. Portable Libapta remains
independent of product media identities, Deck controls, rendering and hardware.
The original collaborator checkout is preserved; the existing isolated consumer
contribution incorporates inspected foundation advances and stays open for review.

### Newly integrated consumer behavior

- Continuous multiple-segment conversion uses `GridSegment::beat_at`, including
  context anchors. Full-source segment coverage, final phase, consecutive ordinals
  across boundaries, exact meter whole-frame/ordinal correspondence and applied
  revision identity are checked before output mutation. Global precedence remains
  explicit; unsupported global data never falls back to local interpretation.
- Identity-checked global segment/explicit caches use caller-owned native segment
  and beat scratch plus independent conversion banks. Scratch may change on error;
  converted banks remain transactional and outlive source bytes/scratch. Cache
  generations remain host-assigned; container v1 has no native generation lineage.
- An experimental `no_std` worker owns a configured portable Session. Requests
  carry the originating catalog/media lease, track ID and present source identity.
  A persistent single lane assigns checked request generations; cancellation,
  replacement, unmount/reinsert and stale delivery fail closed. Each processing
  call uses 256 frames/one core step outside audio. Reads/decoding remain caller
  owned; failures prevent publication and incomplete sessions cannot complete.
- Retained deck pins hold caller banks and inspect actual Deck state. Both playing
  and pending transport requests block replacement. Upgrades require the same
  media/track/source geometry/provider/lineage and a newer generation. A new track
  requires a new pin. The neutral view itself still cannot enforce ownership if
  product callers bypass the pin or retain copied views across invalidation.
- Explicit aligned whole-column sparse overview/detail windows use actual source
  coordinates and the existing RGB565 renderer. Adjacent detail tiles work; holes,
  unaligned crops and partial EOF columns are rejected transactionally. No inferred
  silence, hybrid authority, automatic layer fallback or pixel interpolation.
- The host WAV example uses the worker/pin path and existing product SHA-256 over
  exact input bytes. It renders an independent waveform after worker destruction.
  Its mounted media is a host fixture, not the production USB/filesystem worker.

### Evidence boundaries exposed by real processing

The unchanged real S6 uniform-impulse fixture (8 kHz, 320000 frames, 120 BPM,
amplitude 0.75) publishes a final global segment ending at frame 262144, with
timing that does not bind to its local meter. The consumer correctly rejects it.
Positive single/multiple-segment and explicit global-cache fixtures transport
actual PCM-derived local timing under an explicitly constructed global profile;
they do not qualify the rejected S6 result or improve its DSP accuracy. Hybrid
remains unsupported because the consumed model does not identify override ranges.
No algorithm correction, output normalization, tolerance change or backend switch.

Real worker PCM exercises Deck Sync/Beat Jump, two retained generations, stale
requests/catalog leases, cancellation, source failure, pending transport and
capacity rollback. Test-only allocation counting verifies no allocations during
worker creation, processing and conversion. Real sparse PCM crosses a detail tile
boundary and reaches the rasterizer; output survives session/cache destruction.
See the consumer adapter README for exact acceptance logs and counts.

### Remaining work and independent gates

Production filesystem/Embassy scheduling, Slint selection, storage placement,
complete nested-call stack/timing, DMA/cache safety and physical P4 execution are
still required. Caller buffers and portable compilation do not qualify SRAM/PSRAM
placement or provide a task-stack recommendation. Neither production provider nor
ADR-006/M1R-P1-001 gates were enabled or weakened.

Unknown-duration sparse ownership still requires expanded compiled-C growth,
scheduling, seeding and music contracts before implementation. No new acceptance
is claimed for those profiles, Windows execution, default i686 x87, full platform
or frozen-tool compatibility. Portable key 55734 versus C 55735 remains the known
backend parity boundary. Original musical accuracy and physical hardware gates
remain independent and open.

Legacy allocator classes/order/reallocation, C binary workspace/handle ownership,
reviewed unsafe ABI exports, C packaging and frozen consumers remain deferred as a
separate unfinished workstream, not prerequisites for native Rust integration.

### Verification for this continuation

- Fresh unchanged-core combined baseline:
  `/home/shome/.local/share/libapta-audio/rust-rewrite/native-extended-baseline-20261004T174953Z.log`.
  **123 C tests; 276 ordinary Rust tests and 55 external-C groups in each
  debug/release profile; 34 WAV interchange cases and two all-feature CLI cases**.
  Formatting, Clippy, no-default-features and allocation instrumentation pass.
  No library source changed after this run; this checkpoint changes documentation.
  Prior i686/Windows/AArch64/native-runtime ASan matrices were not rerun here.
- Consumer final-source script `verify-consumer.py`, external evidence root
  `/home/shome/.local/share/Pajoniiir-M1/apta-evidence/`, stamp `20261004T181337Z`:
  **382 workspace tests; 78 focused release tests; 8 adapter ASan integration
  tests plus 1 lifetime compile-fail doctest**. Formatting/Clippy, actual pinned
  Rust 1.95 P4 library compilation, dependency inspection and optimized object
  generation pass. The desktop runtime/IDF/RTOS remain outside normal dependencies.
- `verify-extended-artifacts.py`, stamp `20261004T181426Z`: both host WAV examples
  reproduce exact PPM bytes after worker optimization (800x128, fixture 120 BPM /
  80 beats / 4120 green pixels; silence no tempo/grid and an 800-pixel centerline).
- P4 individual function frames: worker completion **1104 B** and waveform
  **112 B**, down from **7712 B / 7600 B** when they constructed a full snapshot.
  Existing typed getters remove unused detail copying without a new core API.
  Worker push is 1776 B, step 352 B; cache conversion with scratch 2608 B;
  overview/detail windows 128 B / 48 B. These exclude nested calls, caller
  placement, interrupts and runtime overhead: **not task-stack recommendations**.
- The consumer contribution incorporated inspected foundation exFAT advances and
  the collaborator's own subsequent host-check fix before final verification.
  The original collaborator checkout was neither switched nor edited. Production
  firmware/Slint provider selection, C source/ABI/wire and accuracy gates remain
  unchanged. Shared knowledge validation and both repositories' diff checks pass.

## Native catalog filesystem consumer — 2026-10-04

The next integrated consumer portion lives entirely in Pajoniiir. Its immutable
Cargo pin remains `03b0643aaedc7b362a2556d8bcc563b78ac526ec`; Libapta's core API,
DSP, math backend, C implementation/ABI and wire format are unchanged. The existing
borrowed WAV decoder and Session APIs suffice; no second engine or C-shaped layer
was introduced.

### Newly verified path

Pajoniiir selects from both fixed and storage-backed immutable catalog snapshots,
reserves its persistent lane generation before I/O, and retains the originating
lease/path/track ID. Its native `AsyncFileSystem` reads at most 4096 bytes per call
into explicitly bounded caller whole-object storage. Existing product SHA-256
hashes every captured byte, including headers/trailing bytes. Full coverage,
successful file close and WAV validation precede verified job creation. Short
reads work; invalid counts, premature EOF, handle geometry changes, I/O errors,
cancellation, replacement and stale media cannot authorize a completion.

The same portable WAV decoder feeds a geometry-matched Session in at most
256-frame/one-core-step calls. A 17-frame queue deliberately forces partial PCM
acceptance without losing/repeating samples. Generated native FAT32 fragmented
and exFAT contiguous/fragmented files reach 80 beats / BPM x100 12000, actual Deck
Beat Jump/Sync, and exactly 4120 green raster pixels. These are software transport
and consumer tests of the unchanged deterministic local-analysis fixture, not DSP
accuracy acceptance. Retained beat/waveform banks survive source/worker/filesystem
destruction. Allocation instrumentation covers acquisition, hashing, decoding,
processing and conversion with zero observed allocations.

Pajoniiir also adds explicit EOF-aware overview/detail windows. The only permitted
short column ends at the trusted source's declared EOF; starts remain aligned,
coverage must exist, and each source column occupies one display column. This is
not time-proportional resampling. Strict existing APIs, transactional output,
unsupported hybrid authority and global-precedence rejection remain intact.

### Acceptance and limits

- Unchanged-library combined run:
  `native-source-baseline-20261004T185459Z.log`, under the existing Libapta evidence
  directory, passes **123 C tests, 276 ordinary Rust tests and 55 external-C
  groups per debug/release**, **34 WAV interchange and two all-feature CLI cases**,
  formatting, Clippy, allocation instrumentation and no-default-features.
- Consumer `verify-consumer.py`, stamp **20261004T190329Z**, passes **393 workspace
  tests including doctests**, **89 focused release tests including doctests**,
  **19 adapter tests plus one compile-fail doctest under ASan**, formatting,
  Clippy, pinned Rust 1.95 P4 compilation, dependency inspection and object emission.
  No new runtime, std/alloc, IDF or RTOS dependency enters the adapter.
- Consumer external artifact/probe scripts reproduce exact impulse/silence PPM
  output and instantiate source acquisition with actual FAT32/exFAT generic
  backends on RV32. Canonical exact final stamps and object/frame measurements
  are recorded in the consumer README and new external handoff.

This remains an experimental whole-object profile. Caller capacity bounds memory;
large tracks need a future streaming decoder contract before production use in
32 MiB PSRAM. Open/close futures must run to completion; backend in-flight I/O
recovery is not solved by poisoning a cancelled analysis reader. The existing
USB broker's channel ownership and production Embassy scheduling are unchanged.
No production firmware/Slint provider selection or ADR-006 gate is enabled.
Object budgets and individual diagnostic frames do not establish storage placement,
DMA/cache safety, whole nested-call/task stack, timing or physical P4 acceptance.

The persistent single-lane Requests lifetime and separate retained Deck pins remain
required. Generation exhaustion is tested to fail without wrapping or replacing
the preceding request. Unknown-duration sparse ownership still needs expanded
compiled-C growth/scheduling/seeding/music coverage. Hybrid authority, arbitrary
waveform resampling and broader production codec/cache policy remain open.
Legacy custom allocators/layout, reviewed unsafe C ABI exports, packaging and
frozen C consumers remain a separate unfinished compatibility workstream.
The portable key 55734/C 55735 boundary and original musical accuracy gates are
unchanged. i686, Windows/MSVC, AArch64 and native-runtime sanitizer matrices were
not rerun in this consumer-only continuation; earlier evidence remains dated.

## Bounded streaming WAV consumer — 2026-10-04

The portable core now exposes `wav::WavScanner` and `WavLayout` for consumers that
cannot retain full source objects. Incremental framing accepts the same RIFF,
format, padding, data-before-format and trailer profiles as borrowed `Wav`.
It retains constant framing storage (compile-time <=192 B), reports PCM byte
coordinates only after complete input, and fails terminally on invalid framing.
Block decode reuses the existing PCM normalization/invalid-float atomicity path;
no algorithms, C source, public headers, ABI or container format changed.

The Pajoniiir adapter's `streaming` path selects the original catalog identity,
scans/hashes every byte with <=4096-byte reads, closes, then reopens the copied
path with matching geometry. It decodes through 4096-byte caller scratch and
512 f32 samples, retaining partial bytes and partial accepted PCM. A second
full-object SHA-256 must match and the second file must close successfully before
any worker/result escapes. Ancillary/trailing changes fail just like PCM changes.
Each analysis call reads at most once, decodes <=256 frames and runs one core
step; this bounds work units, not backend latency. No filesystem seek is needed.

The host example and native FAT32/exFAT fixtures exercise this path through actual
Deck Sync/Beat Jump and RGB565 rendering, including caller-retained output after
source destruction. The first-pass identity is captured bytes, not proof of
immutable external storage. Two passes cost extra I/O; caller duration/work and
core/output capacity limits still apply. This removes whole-object retention,
not the need for bounded output banks, memory placement and measured scheduling.

A dropped pending read poisons analysis; callers still consume with finish/abort,
drive open/close to completion and recover backend pending operations/handles/DMA.
No additional USB client lane or production provider selection is introduced.
ADR-006 remains gated. C allocator/layout/ABI/packaging, unknown-duration sparse
ownership, hardware qualification and original DSP accuracy remain separate work.
The diagnosed portable key boundary and rejected real S6 fixture are unchanged.

Acceptance evidence and final consumer pin are recorded in the continuation
handoff and consumer README after final-source checks.

Final core checks: `streaming-final-20261004T202709Z.log` passes **123 C tests,
279 ordinary Rust tests and 55 external-C groups per debug/release profile**,
34 WAV interchange cases and two all-feature CLI cases, formatting, Clippy,
no-default-features and allocation instrumentation. The unchanged baseline is
`streaming-baseline-20261004T201749Z.log` (276 ordinary Rust tests). New scanner
checks compare format/geometry/decoded samples exactly with borrowed WAV across
chunk boundaries, mutations, truncation, reordered/duplicate/extensible chunks,
odd padding and trailers. Scanner/block decoding is included in the isolated
allocation counter. `streaming-asan-20261004T203034Z.log` passes **8 focused tests**
including scanner/decoder cases and the existing full session allocation path.
Logs are under `/home/shome/.local/share/libapta-audio/rust-rewrite/`.
Broader i686/Windows/AArch64/runtime sanitizer matrices were not rerun here.

Final consumer continuation passes **400 workspace / 96 focused release tests**,
**26 adapter tests plus one lifetime doctest under ASan**, formatting/Clippy,
pinned Rust 1.95 P4 checks, exact prior impulse/silence PPM output and zero measured
allocations. Consumer source pin remains `a242c4ab1ada6ac2547f63332ef7f7c0f36276fa`.
External consumer evidence: `verify-consumer.py` stamp `20261004T203840Z`, artifact
stamp `20261004T203948Z`, native-source probe `20261004T203949Z`, streaming-source
probe `20261004T204041Z`, under the existing Pajoniiir evidence directory.

P4 diagnostics drove a consumer ownership improvement: synchronous construction,
borrowed asynchronous open/finish and synchronous extraction avoid moving Session
through I/O futures. FAT32 open/finish futures fell from 14592/8464 to 2936/504 B;
corresponding one-poll frames from 18672/12656 to 3136/224 B. Final streaming
workers including handles are 4256/4280 B (FAT32/exFAT), with 1408/1440 B step
futures and 1488/1520 B one-poll frames. Nested sector loading separately uses
1584 B. The adapter README gives explicit caller-bank formulas, object ceilings,
additional nested frames and exclusions. These remain software diagnostics, not
complete task-stack/placement/timing or physical P4 acceptance.

## Consumer policy and full-task storage — 2026-10-04

Pajoniiir's experimental native consumer now enforces explicit per-job object,
exact duration and per-pass work ceilings. Opened object length is checked before
reading; complete first-pass close/framing precedes the exact frames/rate duration
check and source verification. Step exhaustion fails terminally with the handle
still available for finish/abort. Pending reads resume without recharging a step;
dropping a pending read remains terminal. Existing unbounded-policy entrypoints
remain available for callers governing limits externally. Product policy stays
in Pajoniiir; portable source, the immutable Cargo pin, C implementation, headers,
ABI, wire format and numerical behavior are unchanged.

A checked target-sized local-tempo storage plan accounts for existing onset/flux,
queue, native/rendered waveform, TWO beat banks and fixed source/PCM scratch before
allocating caller banks. The 320000-frame / 17-frame-queue / 1250-column /
two-128-beat-bank profile is exactly 108772 bytes. Additional features, other
tracks, filesystem, control, catalog, framebuffers and stack remain additional.
The host example and actual native FAT32/exFAT fixtures use finite work policies;
retained beats/columns and consumer output remain exact. The host example applies
its policy to the opened file, avoiding a separate metadata snapshot.

The adapter can borrow a verified Worker in place after the second close/hash
acceptance. This preserves all delivery gates while avoiding large Session moves
through async extraction/error temporaries. Existing consuming extraction still
returns the original worker on premature use for handle recovery.

Full coroutine/Embassy diagnostics show why one-step frames are insufficient:
with Rust 1.95 and Embassy executor 0.10.0, the initial FAT32/exFAT complete task
pools were 13336/13640 bytes and polling frames 33344/33280 bytes before callees.
Borrowed verified access and separate synchronous construction reduce these to
9792/10096-byte pools and 21008/21424-byte polling frames. Preparation itself uses
6976 bytes, so even that identified nested path requires 27984/28400 bytes before
its own callees/executor/interrupts. This is not a qualified stack size. The future
lives inside the pool; do not double-count Session/worker/child futures. Arrays +
pool + diagnostic native backend total 119156/119468 bytes, still excluding other
owner state and stack. The adapter README owns detailed limits and reproduction.

The complete job also passes an allocation-instrumented host test with every read
suspending once and cooperative yields between steps, ending at 120 BPM, 80 beats
and 4120 green pixels. Actual Embassy task pools are compiled, not enabled or
executed on firmware. External evidence source/lock/object/disassembly and test
are retained by `verify-task-storage-probe.py`, stamp 20261004T210659Z, in the
existing Pajoniiir evidence directory. Production executor features, SRAM/PSRAM,
DMA/cache, full nested stack and timing/coexistence remain unqualified.

The later lease/construction continuation below supersedes the exFAT-handle
blocker. Foundation still needs a uniquely owned analysis client with pending
completion/resource recovery. No Library/Deck channel is
borrowed; firmware/Slint selection and ADR-006 remain gated. Unknown-duration
sparse ownership, broader codec/view profiles, C allocator/layout/unsafe ABI/
packaging and original DSP acceptance remain independent unfinished work. The
known S6 rejection and key coefficient boundary are unchanged.

Fresh unchanged-core combined acceptance:
`consumer-policy-baseline-20261004T211016Z.log` passes **123 C tests**, **279 ordinary
Rust tests plus 55 external-C groups per debug/release profile**, **34 WAV
interchange cases** and **two all-feature CLI cases**, formatting, Clippy,
no-default-features and allocation instrumentation. Core/runtime sanitizer and
broader i686/Windows/AArch64 matrices were not rerun in this consumer-only change.
Consumer final-source acceptance **20261004T210742Z** passes **405 workspace / 101
focused release tests**, **31 adapter tests + one lifetime doctest under ASan**,
formatting/Clippy and pinned P4 checks. Artifacts **20261004T210932Z** are byte
identical; native/streaming probes **20261004T210933Z / 20261004T210938Z** pass.
Shared knowledge validation passes (18 projects, 89 notes, zero broken links).


## Consumer lease and construction integration — 2026-10-05

Portable source/test pin remains a242c4ab1ada6ac2547f63332ef7f7c0f36276fa.
Pajoniiir rechecks the original media lease after async open/read/close and
prepares its existing local-tempo/meter Session directly into an empty caller
control slot. Product policy stays in the adapter; no C or portable algorithm,
format, API or numerical change is required. Native FAT32/exFAT tests retain exact
beats/columns and drive Deck Sync/Beat Jump and RGB565 consumers without measured
allocations. Foundation exFAT broker handles are integrated; the old
ExFatUnavailable blocker is superseded. Analysis-client lifetime, completion
draining and exclusive handle/buffer recovery still precede production selection.

Complete-task polling frames fall from 21008/21424 to 13328/13776 bytes, while
pools grow 16 bytes to 9808/10112 (FAT32/exFAT). Preparation is 7136 bytes, so the
identified poll+preparation subtotal is 20464/20912 before further callees. A
separate panic-abort/forced-frame-pointer inventory records all diagnostic
library frames, matching inspected firmware code-generation settings. This is
not a safe stack size or an executed firmware/executor acceptance test. The
consumer README owns measurements, exclusions and exact reproduction; new
external handoff: `pajoniiir-libapta-native-rust-continuation-2026-10-05-0505.md`
under `/home/shome/.local/share/libapta-audio/handoffs/`.

Fresh unchanged-core combined baseline `consumer-construction-baseline-20261005.log`
passes 123 C tests, 279 ordinary Rust + 55 external-C groups per debug/release,
34 WAV interchange and two all-feature CLI cases. Consumer 20261005T050057Z passes
430 workspace / 104 focused release tests, 34 adapter tests plus one compile-fail
lifetime doctest under ASan, fmt/Clippy, allocation and P4 checks. Exact raster
artifacts and source/task probes pass; final task evidence is 20261005T050332Z.
The probe now emits explicit dated objects rather than choosing newest cache files.
No broader core/runtime/C sanitizers, i686/Windows/AArch64 or physical P4 gates
were rerun. Unknown-duration sparse ownership, production codec/view policies,
C allocator/layout/unsafe ABI/packaging and original DSP accuracy remain open.
The real S6 rejection and portable key coefficient boundary remain unchanged.

## Native constructor and cooperative consumer — 2026-10-05

The borrowed `Session::new` wrapper now permits cross-crate inlining. The same
`with_storage` implementation, validation order, caller buffers and algorithms
remain authoritative; there is no API, allocator, unsafe, C or wire-format change.
A concrete pinned Rust 1.95 RV32 complete-job consumer exposed a large temporary
Result at this boundary. Making the wrapper visible to optimization reduced its
consumer local-tempo preparation frame from 7136 to 128 bytes. This is a measured
compiler result, not a portable stack-size guarantee. The external local-patch
experiment is `task-inline-probe-20261005` / `task-inline-20261005.o` under the
Pajoniiir evidence root; final immutable-pin acceptance is recorded by the consumer.

Pajoniiir's second-pass `StreamWorker::run` borrows caller control, yields after
each incomplete bounded step, and uses the existing open/hash/close and original
lease checks. Processing errors close the handle; cleanup errors take precedence.
Cancellation during reads or cooperative yields poisons delivery while keeping
control available for explicit abort. Backend pending-operation recovery and
non-cancellable open/close obligations still apply. These are consumer policies,
not portable-core executor or filesystem dependencies. Real native FAT32/exFAT
fixtures and the host WAV example use the driver and retain exact neutral output.
Neither firmware nor Slint enables APTA; unique broker client/recovery, placement,
timing, hardware and original DSP accuracy gates remain independent.

Fresh pre-change `consumer-cooperative-baseline-20261005.log` and post-change
`consumer-inline-final-20261005.log`, under the Libapta rewrite evidence root,
both pass 123 C tests, 279 ordinary Rust plus 55 external-C groups in each debug/
release profile, 34 WAV interchange cases and two all-feature CLI cases, with
formatting, Clippy, no-default-features and allocation instrumentation. C remains
unchanged. Expanded unknown-duration sparse ownership and C allocator/layout/ABI/
packaging compatibility are still unfinished separate workstreams. The diagnosed
portable key boundary and real S6 rejection are unchanged.

Optimized AddressSanitizer checks (`consumer-inline-asan-20261005.log`) pass
38 ordinary core/session/allocation/WAV tests; ignored external-C tests are not
counted in that sanitizer run. Portable AArch64 no-default-features compilation
passes (`consumer-inline-aarch64-20261005.log`). Broader runtime/C sanitizers,
i686 and Windows execution were not rerun; consumer ASan/P4 acceptance follows
the immutable pin separately.

Final immutable-pin consumer acceptance: `20261005T064308Z` passes 446 workspace /
110 focused release tests, 36 adapter tests plus one lifetime compile-fail doctest
under ASan, formatting/Clippy/allocation and pinned Rust 1.95 P4 checks. Native
FAT32/exFAT retained outputs now also exercise foundation Deck transport-lane
backpressure: refusal preserves Deck state, and retry emits the exact seek once.
Neither provider selection nor broker-client ownership is enabled.

The complete job keeps both scan and worker control in caller slots. Standard
RV32 future sizes are 4040/4288 B, pools 4416/4664 B, external scan control
672/696 B and worker control 4264/4288 B (FAT32/exFAT). Polling is 8432/8800 B;
preparation is 128 B, making the identified subtotal 8560/8928 B before further
callees. Arrays + pool + external control + diagnostic backend are 118716/119020 B;
no control is counted twice. `write_in_place` frames are separately 4416/4672 B.
Three host complete-task tests include actual Embassy pool initialization/executor
execution without measured allocations and first-pass cancellation recovery.
This does not execute target esp-rtos or P4 hardware. A separate actual combined
firmware compile/link inventory records entry/executor/interrupt disassembly and
4211 frames, with APTA absent; it cannot be added blindly to the task diagnostic
as a complete stack maximum. Large foundation owner frames, indirect callees,
interrupt nesting, simultaneous workloads, placement and physical timing remain.

Reproduction, exact artifacts, revised source-resolved diagnostic scripts,
exclusions and publication are recorded in the consumer README and complete
handoff `pajoniiir-libapta-native-rust-continuation-2026-10-05-0645.md` under
`/home/shome/.local/share/libapta-audio/handoffs/`. Core source remains the published
consumer pin `e93e667ba010d7256e06582f05cf5da0b94846e5`; this final addition is docs only.

## Cooperative scan and consumer effect acknowledgement — 2026-10-05

Pajoniiir's pinned native consumer now drives both WAV passes cooperatively. The
new borrowed `ScanRead::run` yields after each incomplete bounded scan step and
poisons a scan cancelled at either a read or its own yield. Caller control retains
the handle for explicit abort/recovery; successful scanning still requires the
existing framing/hash/duration verification and first close. The driver never
resets limits or selects an executor. Manual scan APIs retain their existing
contract. No portable source, C algorithm/header/ABI/container or Cargo pin changes
were needed; source revision remains `e93e667ba010d7256e06582f05cf5da0b94846e5`.

The isolated consumer integrates the foundation's retry-safe Deck effect contract.
Native FAT32/exFAT output reaches actual Sync, Beat Jump and RGB565 consumers and
exercises transport queue refusal plus downstream failed acknowledgement. The
exact Seek remains queued until successful acknowledgement. This is a neutral
consumer transaction, not enabled firmware playback or device-command execution.
The foundation's existing exFAT dispatch works; a unique analysis broker lifetime,
pending/unexpected completion draining and exclusive handle/buffer recovery remain
owner contracts to establish before adding a production lane.

A remaining diagnostic copy came from explicitly forbidding inlining on the
complete-job async constructor, rather than a Libapta API gap. Allowing constructor
inlining reduces standard RV32 task polling from 8432/8800 B to 4432/4560 B for
FAT32/exFAT. Preparation remains 128 B; identified subtotals are 4560/4688 B before
further callees. Job futures remain 4040/4288 B, pools 4416/4664 B and initialization
frames 4416/4672 B. Arrays + pool + both external control slots + diagnostic backend
remain 118716/119020 B. A separate forced-frame-pointer/panic-abort profile measures
4432/4544 B polling; never mix the two profiles. No complete maximum, placement,
interrupt nesting, DMA/cache or timing acceptance follows from these inventories.

Consumer final-source `20261005T073545Z` passes 454 ordinary workspace tests plus
one lifetime compile-fail doctest, 114 focused release tests plus that doctest, and
39 adapter ASan tests plus that doctest; fmt/Clippy/allocation/P4 checks pass.
Exact raster artifacts `20261005T073645Z`, native/streaming probes
`20261005T073647Z` / `20261005T073652Z`, and complete-task `20261005T073653Z` pass.
The three host task tests include actual Embassy execution with another runnable
task progressing during analysis, zero measured allocations after setup and
first-pass read/yield cancellation recovery. Nested inventory
`task-nested-20261005T073656Z` has 1491 frames; actual combined firmware inventory
`firmware-frames-20261005T073659Z` has 4213 frames, with APTA absent.

Canonical consumer usage, commands and detailed limitations are in its adapter
README. Neither firmware nor Slint selects APTA. Broader native ownership evidence,
C allocator/layout/ABI/packaging and platform matrices, original DSP accuracy, and
physical P4 memory/timing coexistence remain independent unfinished workstreams.

Fresh unchanged-core combined acceptance
`consumer-scan-final-20261005T0738.log` passes 123 C tests, 279 ordinary Rust tests
and 55 external-C groups per debug/release, 34 WAV interchange and two all-feature
CLI cases, formatting, Clippy, no-default-features and allocation checks. Consumer
ASan/P4 checks above were rerun; library/runtime/C sanitizers, AArch64, i686 and
Windows/MSVC were not rerun in this docs-only library continuation. Earlier
acceptance remains dated evidence, not a new execution claim.

## Complete scan ownership and unknown sparse growth evidence — 2026-10-05

Pajoniiir now shares a complete first-pass API between its host WAV example,
actual native FAT32/exFAT fixtures and the complete Embassy job diagnostic.
`SourceRequest::scan` requires an empty caller scanner slot, closes successful
scans, aborts scan errors and preserves poisoned control on cancelled reads or
cooperative yields. Cleanup errors take precedence; open/close completion and
backend recovery obligations remain explicit. The verified geometry boundary
still permits host allocation before synchronous Session preparation. Four new
complete-job tests cover cleanup/cancellation, occupied control, limits and
persistent generation ownership through repeated array reuse. Neutral Deck,
Sync/Beat Jump, retained views and raster behavior remain exact. No Libapta
production source, API, DSP, C product/header/ABI/container or consumer pin changes
were needed. Consumer source remains pinned to `e93e667ba010d7256e06582f05cf5da0b94846e5`.

The existing compiled `sparse_capacity_oracle.c`, already registered in
`rust/check.py`, now tests initially unknown duration as well as known duration.
For 63 and 4096 separated 64-frame fragments it retains the first-pass result,
fills every intervening hole, rejects a conflicting short EOF and finalizes at
8064/524288 frames. Complete wire output compares exactly among unknown-origin
C, known-origin C and native **known-duration** owning sparse processing. The
retained result preserves its original source duration, all span coordinates and
column bytes after merging, EOF and session destruction, and keeps its context
busy until released. This expands growth/retention evidence without introducing
native unknown-duration sparse ownership or claiming its scheduling, seeding,
musical or allocation-failure contracts. Those remain required before that change.

Consumer final-source `20261005T083100Z` passes 458 ordinary workspace tests, 118
focused release tests and 43 adapter ASan tests, each suite also passing its
lifetime compile-fail doctest. Exact artifact/native-source/streaming/task stamps
are `20261005T083148Z`, `20261005T083150Z`, `20261005T083155Z` and `20261005T083156Z`.
Standard RV32 polling decreases to 4256/4336 B, while job futures increase to
4120/4392 B and pools to 4496/4768 B. Preparation remains 128 B; initialization
is 4496/4768 B. Arrays + pool + both external controls + diagnostic backend total
118796/119124 B. This is an explicit resident-storage/polling-temporary tradeoff,
not a maximum stack or placement claim. The separate nested inventory has 1491
frames; actual combined firmware has 4213 frames with APTA absent. Detailed
profile-specific evidence/exclusions remain in the consumer adapter README.

Library final-source acceptance `unknown-growth-final-20261005T0833.log`, explicitly
using `RUSTUP_TOOLCHAIN=1.95.0`, passes 123 C tests, 279 ordinary Rust tests plus
55 enabled external-C groups per debug/release, 34 WAV interchange cases and two
all-feature CLI cases, fmt/Clippy/no-default-features/allocation checks. Counts
stay unchanged because the registered capacity group now tests both duration
origins. The pre-edit unchanged-core runner passed in
`consumer-composed-final-20261005T0826.log`. Focused native/C growth comparison is
`unknown-growth-focused-20261005T0829.log`.

`unknown-growth-asan-20261005T083627Z` passes four ASan/UBSan/leak-checked capacity
oracle executions (known/unknown origin at 63/4096 fragments) with exact paired
wire bytes. Only the oracle is sanitizer-instrumented; its unchanged linked C
archive is not. Reproduction is `verify-unknown-growth-asan-20261005.py` in the
external rewrite evidence root. Broader core/runtime/C sanitizers, AArch64, i686
and Windows/MSVC were not rerun. No physical hardware was operated. Original DSP
accuracy and all C allocator/layout/ABI/packaging gates remain separate.


## Native request reservation and PCM cursor consumer — 2026-10-05

`Scheduler::replace_request_storage` grows borrowed or owned storage without
allocation in core. It preserves all request slots, including terminal records,
IDs, enqueue order, priority aging and focus. Oversized replacement (>16) or
shrinking storage fails before mutation. `request_capacity` exposes the logical
slot capacity. The existing borrowed constructor and default ceiling are unchanged.

`OwnedSparseSession::reserve_requests` and the scheduled pull owner can now grow
an initially small (including zero-slot) request table while Created/Running.
Minimum and actual Vec-capacity bytes must fit the aggregate working-byte limit;
allocation/quota failure leaves work, results, scheduler and accounting unchanged.
Dirty mirrors still block mutation. No implicit growth, terminal-slot recycling,
new generation or source callback occurs. The limit bounds committed storage,
not transient coexistence of old and replacement arrays. C remains unchanged:
its fixed sixteen-slot table is the policy oracle, not an allocation model.

New acceptance covers exact public-C request/demand/terminal traces across sixteen
incremental reservations, preserved priority aging/focus/IDs, quota and allocator
failure/retry, retained generations, live PCM and scheduled-source ownership.
Existing allocation instrumentation also covers borrowed core replacement.
Initially unknown sparse ownership and its scheduling/seeding/musical/failure
contracts remain separate; this change closes only explicit growth of a smaller
native request table within the existing ceiling.

The isolated Pajoniiir streaming worker now advances a cursor over retained PCM
bytes. It compacts only the incomplete frame before another read, moving at most
seven retained bytes for the supported mono/stereo formats instead of moving the
whole unread suffix after each short queue acceptance. Decode/validation order,
one-read/256-frame/one-core-step bounds, both hashes/closes and cancellation
ownership are preserved. This is a byte-copy reduction, not measured throughput
or target timing acceptance. Its new format matrix covers all four PCM formats,
mono/stereo, ordinary/extensible reordered framing, one-byte/odd/full reads and
one-/seventeen-frame queues, including a partial final waveform column. Actual
fragmented FAT32 and contiguous/fragmented exFAT also feed every format to the
existing retained Deck/Sync/Beat Jump/renderer path. Detailed consumer contracts,
measurements and evidence remain in the adapter README.


Library acceptance: `request-growth-combined-final.log` passes 123 C tests,
282 ordinary Rust tests and 56 enabled external-C groups per debug/release,
34 WAV interchange and two all-feature CLI cases, fmt/Clippy/no-default-features
and allocation instrumentation. The pre-edit baseline is
`continuation-20261005-baseline.log`. `request-growth-asan-runtime.log` covers the
complete owning runtime including enabled external-C comparisons; focused portable
scheduler/session allocation checks are in `request-growth-asan-core.log`.
ASan/leak instrumentation applies to Rust, not the unchanged linked C oracle
archive. No AArch64, i686 or Windows matrix or physical hardware was rerun here.
Consumer final-source diagnostics and the external handoff follow separately.


Final owning-runtime ASan/leak acceptance is 62 cases, including enabled external
C comparisons; focused portable ASan is eight tests. Consumer acceptance on the
new immutable library revision `25d09de364e9507532c0508c838a8fecf0772d13`, stamp
`20261005T091217Z`, passes 459 workspace / 119 release / 44 adapter ASan tests plus
one lifetime compile-fail doctest in each suite. Original artifact bytes remain
exact (`20261005T091507Z`). Native/streaming/task probes are `20261005T091511Z`,
`20261005T091516Z`, `20261005T091517Z`; the last passes three complete-job host tests.

The cursor adds eight resident bytes to each measured RV32 worker control
(4272/4296 B FAT32/exFAT). Standard futures/pools/poll/preparation remain
4120/4392, 4496/4768, 4256/4336 and 128 B respectively. Arrays + pool + both controls
+ diagnostic backend total 118804/119132 B. The separate forced-frame-pointer
inventory (`task-nested-20261005T091525Z`, 1491 records) has 4256/4352 B polling:
exFAT grows 16 B in that profile only. Actual combined firmware inventory
`firmware-frames-20261005T091530Z` remains 4213 records with APTA absent. These are
software diagnostics, not complete call-path maxima or hardware budgets. Unique
foundation-owned analysis-client/recovery, production retained storage/provider
selection, original DSP accuracy and C compatibility gates remain unchanged.

## Pajoniiir owned analysis-client contribution — 2026-10-05

The isolated consumer now supplies the missing analysis ownership bridge in its
foundation `pajoniiir-media-fs` crate and USB0 broker wiring. A dedicated once-only
endpoint reuses the existing request queue and native FAT32/exFAT engines. The
client retains original lease, pending operation/ticket, actual handle and owned
buffer across cancelled futures; explicit recovery drains and closes before
reuse. Unexpected completions are retained rather than discarded, stale reads
cannot write consumer scratch, and logical file/ticket generations do not wrap.
Short read limits preserve whole-buffer ownership at WAV framing/EOF boundaries.

Existing SourceRequest/StreamWorker APIs consume this AsyncFileSystem bridge
without a portable-core change. Both full-object hashes and both closes still
gate delivery. Existing retained banks, Deck pins, neutral transport and waveform
consumers are reused. The actual FAT32/exFAT fixtures traverse the bridge; host
recovery/repeated-job tests and complete Embassy task diagnostics cover its
software ownership path. Consumer README owns the exact contracts and acceptance.

Libapta source, C oracle, public API/ABI, container, numerical behavior and pinned
portable revision remain unchanged. No product broker/executor policy enters
Libapta and desktop libapta-runtime remains excluded from firmware. The contribution
is reviewable without enabling the production provider. Owner adoption of the
lane/lifetime contract, persistent task and SRAM/PSRAM bank placement remain
separate decisions; hardware DMA/cache/interrupt/coexistence/timing, original DSP
accuracy and deferred C compatibility remain independent gates.

Final unchanged-library acceptance `analysis-owner-combined-20261005.log` passes
123 C tests, 282 ordinary native Rust tests and 56 enabled external-C groups per
debug/release, 34 WAV interchange cases, two all-feature CLI cases, formatting,
Clippy, no-default-features and allocation instrumentation. Consumer acceptance
`20261005T094935Z` passes 463 workspace / 122 focused release / 47 adapter ASan
tests plus the lifetime doctest in each suite. Complete Embassy host and P4
probe `20261005T095219Z`, nested `20261005T095224Z` and actual combined firmware
`20261005T095227Z` pass. The consumer README records the separate broker profile,
resource exclusions and reproduction; these do not qualify physical P4 behavior.

## Pajoniiir persistent consumer owner — 2026-10-05

The isolated consumer now keeps the actual owned broker client, request generation
owner, catalog selection and reusable working-array borrows outside cancellable
jobs. It recovers the same endpoint before replacement/repeated work, drives the
existing two-pass native consumer, and exposes accepted output through separately
retained banks and the existing neutral Pin boundary. Logical job controls may be
dropped only because this concrete client preserves actual pending resources.
Both complete hashes and both closes still gate delivery; no timeout or USB/DMA
cancellation is implied by dropping a job.

The optional firmware compile path uses the actual USB0 Analysis endpoint,
foundation retained Library catalog, lifecycle snapshots and existing PSRAM
allocator/StaticCell storage mechanisms. It does not claim an endpoint at boot,
spawn analysis, or select the production provider. Repeated native FAT32/exFAT
fixtures and real host Embassy execution cover cancellation/recovery, generations,
retained pins and neutral consumers. Host delayed completions are not USB evidence.
The consumer README owns the exact contracts, diagnostics and reproduction.

Libapta code, numerical behavior, C/ABI/container and portable pin are unchanged;
no product dependency or desktop runtime enters the portable firmware path.
Owner adoption still decides triggers/scheduling, capacity/limits, retained-bank
retirement and quarantine/hung-backend handling. Physical memory/DMA/cache/interrupt/
audio-coexistence/timing, original DSP accuracy and deferred C compatibility remain
independent gates. Compiler inventories are not complete stack or hardware budgets.

Consumer final acceptance `20261005T102601Z` passes 465 workspace, 124 focused
release and 49 adapter ASan tests plus its lifetime doctest; original artifacts
remain byte-identical (`20261005T103149Z`). Complete host Embassy/storage
`20261005T103158Z` passes three tests; nested and ordinary firmware inventories are
`20261005T103203Z` / `20261005T103206Z`. Actual USB0 owner compile/link inventory
`owner-firmware-frames-20261005T103211Z` explicitly emits unselected code with
link-dead-code/forced frame pointers. The consumer README records its 5696-B future,
5752-B pool, retained-array/owner sizes and precise component exclusions. These
are different compiler profiles, not hardware budgets or total stack maxima.

Unchanged-library combined verification `persistent-owner-combined-20261005.log`
passes 123 C tests, 282 ordinary Rust tests plus 56 enabled external-C groups in
each debug/release profile, 34 WAV interchange and two all-feature CLI cases,
formatting/Clippy/no-default-features and allocation checks. No broader C/runtime
sanitizer or Windows/i686/AArch64/hardware qualification was rerun. The ordinary
combined owner-feature firmware link and both firmware dependency exclusions also
pass; all verification commands ran serially with at most two build/test workers.

## Pajoniiir long-lived owner handoff — 2026-10-05

The isolated native consumer now provides a real unspawned analysis service loop.
The retained Library catalog transfers only original lease/path/track identity;
its receiving persistent owner alone issues request generations. Bounded commands
apply latest-received replacement, explicit cancellation and recovery retry. The
same concrete Client preserves pending I/O and quarantine across job or recovery
cancellation, and drains/closes before replacement. Both full hashes and both
successful closes still gate output.

Retained banks move to the product boundary without self-reference or allocation.
Fresh media, read-only current delivery authority and actual Deck state gate
acceptance. Short neutral views borrow the bank; stopped/non-pending Deck state
and released views gate explicit retirement. No free bank rejects analysis rather
than reclaiming a playing/pending pin. Actual USB0 Embassy channels, Library enqueue,
ProductRuntime acceptance, PSRAM/StaticCell storage and infinite task compile under
`apta-owner-compile`; main does not claim/spawn/select this provider. See the
consumer README's **Long-lived owner handoff** for precise policy and diagnostics.

Native FAT32/exFAT fixtures run the loop through neutral consumers, and the host
Embassy executor exercises loop cancellation/replacement with a live heartbeat.
Host delayed completions are not USB/DMA execution. Libapta implementation, C,
ABI/container, numerical behavior and portable pin are unchanged; no product
policy or executor dependency enters Libapta. Production scheduling/triggers,
approved capacities and quarantine/hung-backend decisions require adoption review.
Physical placement/DMA/cache/interrupt/timing/audio coexistence, original DSP
accuracy and deferred C compatibility remain independent gates. Final acceptance
is recorded below and in the complete external handoff.

Consumer acceptance `20261005T141054Z` passes 468 workspace / 127 focused release /
52 adapter ASan tests plus two lifetime doctests per suite, formatting/Clippy/
allocation/P4 checks. Original raster bytes remain identical (`20261005T142018Z`).
Complete real Embassy loop/task probe `20261005T142027Z` passes all three tests.
Concrete actual-USB0 loop diagnostics `owner-firmware-frames-20261005T142108Z`
observe a 6344-B future, 6392-B pool and 1000-B Service (including Owner), with
7465 frame records under the distinct link-dead-code/forced-frame-pointer profile.
The consumer README owns exact channel/retained-array/component sizes and
exclusions; the 126500-B selected-component subtotal is not a total memory budget.
Ordinary firmware and nested inventories remain separate compiler profiles.

Unchanged-library `service-owner-combined-20261005.log` passes 123 C tests,
282 ordinary Rust tests plus 56 enabled external-C groups in each debug/release
profile, 34 WAV interchange and two all-feature CLI cases, formatting/Clippy/
no-default-features/allocation checks. Ordinary combined owner-feature firmware
link and both firmware dependency exclusions pass. Checks ran serially with at
most two build/test workers; no hardware or broader compatibility run occurred.

## Pajoniiir actual product-owner lifecycle — 2026-10-05

The isolated consumer now executes its existing firmware ProductRuntime together
with the native Service. The product owns accepted banks, uses their borrowed
neutral views in Deck controls/waveforms, and handles bounded catalog selection,
delivery refusal, media invalidation and recycling. Product intent revisions
prevent delayed same-track/superseded delivery without touching the service's
Requests counter. Retirement waits for stopped/non-pending transport, an empty effect lane and
completion of its one ticketed in-flight operation at the audio/timeline boundary.
Downstream queue acceptance alone cannot release Cue's pending Pause/Seek pin. Recycling
backpressure keeps ownership in bounded product slots.

Host tests source-include the actual owner; native FAT32/exFAT fixtures and the
real host Embassy probe use it. The optional P4 compile path wakes the existing
controller/product owner for catalog, service and media events while retaining
its pending USB wait future. No analysis endpoint is claimed, no analysis task
is spawned, and no production provider is selected. The consumer README's
**Actual product-owner lifecycle** defines policy and remaining gates.

Libapta implementation, portable pin, DSP, C/API/ABI and container are unchanged.
Software evidence does not qualify physical placement, DMA/cache, interrupt/FP
nesting, timing/audio coexistence or original DSP accuracy. Compiler inventories
remain profile-specific, not total stack or hardware budgets. Production adoption
still approves capacities, triggers and backend quarantine/hung-operation policy.

Final consumer acceptance `20261005T155814Z` passes 470 workspace / 129 focused
release / 54 adapter ASan tests, plus two lifetime doctests per suite and
formatting/Clippy/allocation/portable-P4 checks. Native filesystem fixtures execute
the actual product owner; the real host Embassy probe passes at `20261005T160654Z`.
Concrete USB0/product inventory `owner-firmware-frames-20261005T160723Z` records
6352/6400-B Service future/pool and 13400/13448-B actual USB1 owner future/pool,
including its 6728-B ProductRuntime. The consumer README gives exact individual
frames, storage, profile configuration and exclusions; these are not system budgets.

Unchanged-library `product-completion-combined-20261005.log` passes its complete
combined Rust/C, interchange, formatting/Clippy/no-default/allocation checks.
The serial consumer remainder also passes raster identity, native/streaming/task
probes, ordinary firmware link and default/owner dependency exclusions. No hardware,
production activation or broader legacy compatibility qualification is implied.


## S6 coverage and independent DSP evaluation — 2026-10-05

The [source-linked evaluation](DSP-COVERAGE.md) reproduces the original consumer
rejection and portable key boundary, then establishes exact C/Rust payload parity
across 30 known/unknown/dynamic S6 window/EOF cases in debug and release. Complete
source input and Final/declared coverage can coexist with missing segment timing;
full-length segment cases still disagree with local meter. The original 320000-
frame fixture ends segment timing at 262144. This is inherited C behavior, not a
justified Rust-only correction. No production DSP, C/API/ABI, portable backend,
consumer source or immutable dependency pin changes.

The new `rust/tests/s6_coverage.rs` runs automatically in both external-C phases
of the combined runner. Optional external evidence output preserves original PCM,
paired containers and CSV measurements without overwriting a previous run. The
unchanged consumer one-step rejection, eight-backend key audit and high-precision
coefficient diagnostic were rerun separately. A bounded one-step C drain exhaustion
at the 64-bin minimum is retained as a separate observation, not normalized into
parity or hidden by changing its guard. Existing native termination distinctions,
clock/mask/retained-result tests and allocation instrumentation remain authoritative.

Evidence root:
`/home/shome/.local/share/libapta-audio/rust-rewrite/dsp-coverage-20261005/`.
The dated external handoff owns publication/CI and exact source hashes. This is a
bounded reproducible evaluation and regression addition, not renewed musical
accuracy acceptance. Original DJ corpus failures, interior/ring coverage, consumer
owner adoption/production activation, hardware and deferred C compatibility gates
remain independent. Keep rejection explicit; extending the tail does not repair
meter binding or prove timing accuracy.

## Interior S6 rejection and resident ring evidence — 2026-10-05

The [expanded evaluation](DSP-COVERAGE.md#interior-rejection-and-actual-s6-ring-replacement--2026-10-05)
closes a test-coverage gap with 18 known/unknown/budget/dynamic profiles using
actual 16384-bin S6 replacement. Before the correction below, equal-tempo consolidation spanned a rejected
interior window; a tempo change leaves a gap. Latest post-replacement output
covers only resident suffix evidence, even with Final state. Retained caller-owned
prefix graphs survive replacement, EOF and writer destruction unchanged.

Six payloads match unchanged C exactly in 16 cases. The two bounded replaced-ring
cases explicitly preserve a newly characterized EOF lifecycle difference: C skips
follow-up and retains revision 384 with an omitted tail; native existing follow-up
produces revision 385 with an omitted prefix. The test checks both exact outcomes;
it does not claim all-case parity or normalize revisions. Read-only C traces
explain the gate and reproduce original oracle bytes. That historical evaluation changed no production code. The explicitly authorized
native correction below supersedes its consolidation and overflow behavior.

`rust/tests/s6_ring.rs` runs in both combined external-C phases. Raw PCM, paired
containers, retained results, traces and manifest are external under
`/home/shome/.local/share/libapta-audio/rust-rewrite/s6-interior-ring-20261005/`.
The dated handoff owns final verification/publication. Full-source streaming
history and accepted-window provenance need a separate design; meter/accuracy,
slow replacement schedules, sparse gaps, owner adoption, hardware and deferred C
compatibility gates remain open. Preserve explicit consumer rejection.


## Honest S6 consolidation and bounded overflow — 2026-10-05

Native [GlobalAnalysis](../../rust/src/global_analysis.rs) now requires actual
adjacency before merging similar-tempo accepted windows. At eight segments it
omits unrepresentable windows with degradation instead of extending unsupported
timing. Multiple equal-tempo islands no longer imply dynamic tempo or implicit
hybrid output. Grid flags participate in revision signatures so flag-only capacity
degradation publishes a new revision. C is unchanged; intentional complete-payload
differences and all unchanged comparisons are explicit.

The [canonical correction record](DSP-COVERAGE.md#rejected-window-consolidation-correction--2026-10-05)
owns exact geometry, range/ordinal semantics, capacity/representation boundaries,
publication and consumer rejection. Public storage, no_std, container and lifecycle
contracts remain intact. Final and the evidence envelope still do not prove full
segment support. This corrects coverage honesty; it neither reconstructs timing
nor establishes musical accuracy. Tail loss, ring-prefix history, meter binding,
portable key rounding and the known C drain failure remain separate observations.

The existing 18-case oracle matrix now asserts complete expected C/Rust payloads
for five corrected interior cases; eleven cases retain full six-payload parity,
and two retain the existing native EOF follow-up divergence. The established
capacity fixture asserts both entire output geometries and all discrete beats.
Five private-stage boundary tests plus one publication/exhaustion/retention test
are added. An external probe uses the unchanged actual consumer validator on
corrected known/unknown one-step PCM output: both real output and a gap-isolating
meter fixture reject transactionally without fallback. No consumer pin/source,
PR scope or production activation changes; full consumer/P4 runners are therefore
not new acceptance claims for this independent library correction.

Dated raw evidence and exact final verification/publication:
`/home/shome/.local/share/libapta-audio/rust-rewrite/s6-adjacency-20261005/`.
Complete handoff:
`/home/shome/.local/share/libapta-audio/handoffs/pajoniiir-libapta-native-rust-continuation-2026-10-05-s6-adjacency.md`.
Use Rust 1.95.0, two build/test jobs and serial commands; unset the evidence output
variable for combined verification. No sanitizer/platform/hardware qualification
is inferred from these safe consolidation changes. Remaining independent work is
frozen-evidence validation for slow scans after ring eviction, coherent streaming
history, meter/accuracy and deferred C ABI/platform compatibility. Foundation
adoption, actual execution-completion wiring, resource placement and physical P4
qualification remain owner/hardware-dependent.

## Frozen S6 evidence continuation — 2026-10-21

Continued on `rust-rewrite` from
`3d757c65bd29fb66b561cac4640a52dbf687c87d`. The supplied 2026-10-04 native
integration handoff agrees with the established direct-Cargo/no_std architecture;
its proposed adapter work is historical and superseded by the consumer records
above. Product conversion and ownership remain in Pajoniiir. C ABI emulation and
ESP-IDF are not prerequisites for that native consumer.

The [frozen-evidence correction](DSP-COVERAGE.md#frozen-s6-scan-boundary-energy--2026-10-21)
removes live ring reads at active S6 window boundaries. The regression first
reproduced changed grid geometry from identical frozen evidence after eviction,
then checks sixteen stage-level replacement/budget profiles. Existing storage
holds the boundary energies; no extra state, allocation or DSP rule is added.

The remaining priority is coherent streaming history and explicit accepted
support across revisions, followed by meter/global-grid consistency and
algorithmic development evidence. This fix does not join prefix/suffix revisions,
infer missing beats, activate a product provider or close P4/accuracy gates.

## Experimental S6 window history — 2026-10-22

The opt-in [bounded history experiment](S6-HISTORY-EXPERIMENT.md) adds a
caller-owned, append-only record of actual source-aligned S6 window verdicts.
It inspects original bin evidence through the unchanged estimator, records gaps
and capacity loss, and preserves earlier records through ring replacement.
It is a native diagnostic view, not a splice of published grid revisions and
not a new authoritative transport grid. Default builds exclude it.

The next conversion step must establish bounded supported ranges, stable
ordinals/revisions and meter binding before publication or consumer adoption.
No C ABI, container, product provider or release gate changes here.

Host verification passes the unchanged default combined matrix (123 C,
289 ordinary Rust and 58 external-C groups per debug/release profile), 36
feature tests per profile, the explicit 129-window real-PCM release case and
36 AddressSanitizer/leak tests. The experiment record owns exact scope,
resource measurements and external evidence location; musical accuracy and
physical-device acceptance remain open.

## Provisional history-grid conversion — 2026-10-22

The same experimental feature now offers a bounded two-pass conversion into
caller-owned provisional segments and exact supported ranges. Original window
estimates are preserved, unsupported windows remain gaps and conversion failure
leaves output untouched. Source-window IDs and represented-beat ordinals remain
stable when records are appended with the same caller revision. This is a native
graph, independent of the resident S6 view and existing eight-segment wire limit.
See the [conversion contract](S6-HISTORY-EXPERIMENT.md#provisional-segment-conversion-continuation).

Meter/global-grid binding, stable publication, wire export, consumer adoption and
hardware/accuracy gates remain open; no transport provider is selected.

Verification passes 41 feature tests in both profiles and with AddressSanitizer,
including converter failure atomicity and allocation instrumentation. The real
129-window PCM test now expands every converted beat inside its supported range.
The default C/Rust, ABI/container, CLI interchange and no-default checks pass;
see the experiment record and external `rust-s6-grid-20261022` report for hashes
and exact evidence boundaries.

## Mechanical meter/history-grid binding — 2026-10-22

The experimental `bind_meter_into` associates already scoped meter labels with
an exact grid revision, supported segment and actual whole-frame/ordinal beat.
Full Q32 coordinates are retained, label state is capped at provisional, and
partial input stays partial. Gaps, independent-window crossings, inconsistent
public grid views and local/global coordinate mismatches reject transactionally.
No ordinal rebasing, nearest-beat search or new downbeat estimator is introduced.

The actual local-meter fixture remains rejected because its range extends
beyond supported global timing. Synthetic matching labels exercise the successful
association path only; neither proves musical phase. Source-scoped ownership,
stable publication, actual algorithm alignment and product adoption remain open.
See the [binding contract](S6-HISTORY-EXPERIMENT.md#mechanical-meter-binding-continuation).

The exact local candidate passes default/all-feature workspace tests (289/308
in each debug/release profile), 46 sanitizer tests, no-default compilation,
Clippy and allocation checks. The real local-meter fixture still rejects; the
coordinate-binding tests do not claim a downbeat accuracy improvement. Previous
full C/oracle/CLI evidence is retained separately, not reported as newly run.

## PCM evidence and independent provisional publication — 2026-10-22

Continued from `1876eb34a9169299ece0d908927850e6f6e79670`. The same opt-in
feature now captures fine PCM attack evidence and selects meter phase on each
history window's exact Q32 lattice. Independent caller-owned publication retains
source/lineage, generation/revision, lifecycle, grid support, bound meter and
unsupported/capacity verdicts. Neither default DSP nor the existing local meter
is changed. See [the pre-registered experiment and results](S6-LATTICE-METER-EXPERIMENT.md).

Software verification passes 289 default / 315 all-feature tests per debug and
release profile, 53 focused AddressSanitizer/leak tests, Clippy, no-default checks
and allocation instrumentation. The three-case generated end-to-end musical
probe is rejected, despite exact coordinate binding; seven declared-lattice
accent phases work in isolation. A passing regression reproduces that rejection
and is not musical acceptance. Formal corpus and physical P4 gates were not run.

The current native validator refuses the unpromoted graph; a direct probe of the
unchanged Pajoniiir subset converter yields no playback grid and retains its
generation/source guards. Product-owner adoption and the original end-to-end
completion criterion remain open. Next: pre-register and evaluate an upstream
S6 tempo-family/lattice-selection candidate; preserve these failed fixtures and
default behavior. Exact source inventories and logs are external under
`D:/AI/LIBAPTA/outputs/rust-s6-lattice-20261022/`.

## Sparse-attack timing selection — 2026-10-22

The [separate selection experiment](S6-ATTACK-GRID-EXPERIMENT.md) confirms the
coarse refinement and half-tempo ranking failures with read-only baseline traces,
then adds a new opt-in lattice based on sparse observed PCM attacks. It requires
both `experimental-s6-attack-grid` and `WindowHistory::enable_attack_grid`.
Caller-owned selection records retain the original/candidate verdict per source
window. Unavailable, irregular or insufficient evidence produces unsupported
timing without fallback; all accepted timing and meter remain provisional.

The three generated reproductions are fixed. A manifest-frozen 36-case synthetic
challenge improves from 2/36 to 36/36 complete grid/meter/downbeat cases, with 34
fixes, no breaks and no abstentions on that sparse set. Existing baseline failures
remain unchanged tests. This is not recorded-music transfer or formal acceptance.

Exact-source verification passes 289 default, 315 history-only and 320 all-feature
workspace tests in each debug/release profile, 58 sanitizer tests, Clippy,
no-default checks and zero-allocation instrumentation. Source inventories, trace,
manifest, per-case results and logs are external under
`D:/AI/LIBAPTA/outputs/rust-s6-selection-20261022/`. C, default resident S6,
GGRD/REVN, consumer pin/provider, version and production defaults are unchanged.

Next: prepare a reproducible opt-in recorded-development evaluation using the
canonical preparation/privacy tools and native diagnostics. Freeze the candidate
and input partition before scoring, measure abstentions and false beat-level
lattices as well as emitted accuracy, and keep formal holdouts closed. Dense or
syncopated audio is outside the candidate's demonstrated sparse assumptions;
do not promote it based on these now-open synthetic fixtures. Trusted native
publication/owner adoption and physical P4 acceptance still follow that evidence.

## Recorded development coverage — 2026-10-22

The [frozen recorded probe](S6-RECORDED-DEVELOPMENT.md) adds an explicit host-only
diagnostic binary and hash-bound paired runner. It uses the already-spent 60
canonical DJ sources, analyzing exactly the first 30 seconds of each, with no
DSP or threshold change. The sparse candidate produces no supported timing in
360/360 windows (`InsufficientEvents`); the original history supports 360/360
and estimates meter in 288. These are coverage counts, not labeled correctness.
All drains, capacities, full-file hashes and retained baseline verdicts match.

The predeclared zero-coverage veto rejects sparse-candidate promotion to recorded
music. Formal holdouts/fresh inputs are untouched; no verified machine-readable
frame labels were used, so accuracy and false-lattice rates remain unmeasured.
The new JSON is provisional diagnostics, not .apta/FINAL/native publication.

Tooling verification passes 289 default / 320 all-feature tests in debug and
release, five native development-protocol tests with release and sanitized
binaries, Clippy and no-default checks. Exact source/binary/manifests and the
aggregate coverage report are retained outside Git under
`D:/AI/LIBAPTA/outputs/rust-s6-recorded-20261022/`. No production provider, version,
release, commit or push changes accompany this local checkpoint.

Resume with a newly pre-registered onset/novelty front end for continuous audio,
using labeled open-development data to distinguish rhythmic beat level from
acoustic event spacing. Do not tune the rejected sparse detector against these
results. Keep canonical tooling, explicit unsupported ranges and all existing
source/generation/publication safeguards; product adoption and P4 remain later
independent gates.

## Continuous-PCM novelty front end — 2026-10-22

The [pre-registered energy-novelty experiment](S6-NOVELTY-EXPERIMENT.md) adds
`experimental-s6-onset-grid`, `WindowHistory::enable_onset_grid` and runtime
`onset-diagnostics` / `--mode=novelty`. It compares block energy with preceding
background and selects local peaks; the existing event-to-grid vetoes and meter
scoring remain unchanged. Core processing still uses caller-owned storage and
allocates nothing. Host ring storage grows by 16 KiB only with the new feature;
the named novelty/event scratch arrays total 5 KiB before frame overhead.

All 60 frozen spent-development prefixes complete in all three modes. Novelty
changes the failure reason from insufficient events to irregular lattice in
all 360 windows, but produces no supported grid or meter. The zero-coverage veto
therefore rejects promotion. All 120 old coarse/sparse files remain identical
to the prior recorded run. Musical fixes/breaks and accuracy remain unmeasured
without verified frame labels; formal holdouts and fresh inputs were unopened.

Verification passes 289 default / 322 all-feature tests per debug/release,
45 focused sparse-only tests and six release diagnostic-protocol tests, Clippy,
rustfmt, no-default-library compilation and actual Session allocation counting.
AddressSanitizer/leak detection also passes 60 focused core/history tests and
six instrumented-native protocol tests; Python/prebuilt std are uninstrumented.
Exact source, baseline/candidate inventories, reports and logs are retained
outside Git under `D:/AI/LIBAPTA/outputs/rust-s6-novelty-20261022/`. This is a local
development checkpoint; production provider, native consumer pin and release
state remain unchanged.

Next: obtain independently verified open-development beat/downbeat coordinates
and pre-register beat-lattice selection over multiple acoustic events, including
tempo-family ambiguity and the onset representation's timing resolution. Keep
the frozen rejected front ends as baselines. Product adoption and physical P4
qualification still follow successful independent musical evidence.

## Label recovery and event-lattice oracle — 2026-10-22

The [new registered oracle](S6-EVENT-LATTICE-EXPERIMENT.md) recovers the ignored
verified labels whose exact SHA-256 matches the recorded official export.
All 60 IDs match the canonical audio. Labels now permit development correctness
measurements; the dataset remains spent, with no new acceptance claim.

An explicit `experimental-s6-onset-trace` / runtime `onset-trace-diagnostics`
feature captures actual native peak frames/strengths into caller-owned records.
Trace capture adds 2056 host bytes per selected window and allocates nothing in
core processing. Non-trace selection records remain 64 bytes. The development
runner verifies complete trace identity, unchanged stripped evidence and all
180 byte-identical retained native outputs. A separate host oracle proposes
grids from event pairs and scores weighted beat support, without using labels
to choose periods/phases or synthesizing meter on a different grid.

On the same 360 windows, coarse S6 has 235 correct periods, 106 all-beat phases
and 95 joint-correct grids. The oracle emits 65 proposals: 21 correct periods,
16 joint-correct grids and 49 wrong emitted lattices. Its six fixes come with
85 breaks (10 wrong emissions, 75 abstentions), so the predeclared gate rejects
native selector implementation. Thresholds and formulas remain frozen.
The oracle's zero high-confidence errors reflect its confidence cap of 49;
they do not establish musical accuracy. These constant-reference window metrics
cannot replace dense beat annotations or the frozen FINAL acceptance workflow.

Verification passes 289 default / 323 all-feature workspace tests per debug and
release, 45 sparse-only / 47 non-trace-onset focused tests, seven trace-protocol
tests and five host-oracle tests. Clippy, rustfmt, no-default-library checks and
the actual Session allocation counter pass. Source, hash-bound reports and logs
include 61 focused sanitizer tests and seven protocol / five host-oracle tests
with instrumented native execution; Python/prebuilt std remain uninstrumented.
All artifacts are retained outside Git under
`D:/AI/LIBAPTA/outputs/rust-s6-beat-events-20261022/`.
The full C/oracle, actual consumer and physical P4 matrices are not rerun here.
Production provider, consumer pin, version and release state remain unchanged.

Next: bring the previously defined ASAP/Ballroom development partitions and
source-aligned beat/downbeat references into the native diagnostic path, without
opening their holdouts. Keep this failed oracle and recovered DJ labels as
regressions, then pre-register any genuinely new phase/tempo-family model before
coding/scoring it. No native selection or product adoption follows this result.

## External ASAP native development baseline — 2026-10-22

The [development-only preparation and dense-reference probe](ASAP-NATIVE-DEVELOPMENT.md)
restores the pinned ASAP v1.2 source/seed and renders only its 40 development
performances, 20 per reference meter. A filtered Git cache contains zero formal
holdout MIDI blobs. The canonical renderer and its legacy default remain intact;
explicit `--development-only` refuses nonempty output and declares its split.

The unchanged native binary runs all 240 windows in coarse/sparse/novelty modes.
Annotations fully cover 160 windows; 80 boundary windows retain explicit unknown
context. Coarse emits 238 grids, with 1/160 confirmed periods, 5/160 all-beat
phases and 1/160 joint-correct windows. Of 2290 scorable predicted beats, 632
match phase and 149 match local annotated period. Meter is correct in 106/183
emissions, downbeat in 21/169 scorable records. Sparse and novelty remain empty.
This is rendered piano stress/development evidence, not a FINAL DJ gate or a
rerun of the rejected event oracle.

Nine preparer and four dense-reference tests pass, including legacy behavior,
no holdout access, source offsets, variable tempo, half-tempo aliases and unknown
boundaries. All Rust processing/runtime/test-driver source and binary hashes
remain identical to the prior verified checkpoint; its full Rust/sanitizer
evidence was not rerun for these Python-only changes. Exact tooling/source/data
hashes and reports are external under
`D:/AI/LIBAPTA/outputs/rust-asap-development-20261022/`.

Continued by the recorded-music baseline below; all formal holdouts and fresh
DJ inputs remain closed.

## External Ballroom native development baseline — 2026-10-22

The [Ballroom development-only baseline](BALLROOM-NATIVE-DEVELOPMENT.md) restores
the frozen 20 triple / 20 common-time cohort using published archive checksums.
Only its forty development WAVs are extracted/decoded; source metadata and tar
headers preserve the canonical partition. The compressed archive includes
holdout payloads, but no holdout audio is materialized or analyzed. Canonical
conversion preserves original duration; the unchanged native binary analyzes
at most thirty seconds per recording and completes all 240 windows.

Reference annotations cover 165 complete windows and leave 75 explicitly
incomplete. Coarse S6 emits 239 grids, with 27/165 confirmed periods, 31/165
all-beat phases and 9/165 joint-correct windows (0/84 triple, 9/81 common time).
Phase matches 836/2398 scored beats, local period 708/2398. Meter is correct in
107/196 emissions and downbeat in 21/188 scorable records. Of thirteen
high-confidence grids, three are confirmed correct, four wrong and six unknown
from boundary context. Sparse and novelty still emit no grid. This does not
qualify musical accuracy, confidence safety, FINAL output or hardware.

Eight Ballroom, six dense-reference and nine ASAP preparation tests pass.
The identical score function and native source/binary hashes preserve the
previous checkpoint; no native/C/product/P4 test matrix is rerun. Exact
snapshot, provenance, data identities and reports are retained externally at
`D:/AI/LIBAPTA/outputs/rust-ballroom-development-20261022/` and the documented
private WSL path. All changes remain local on `rust-rewrite`.

Continued by the registered experiment below. Production provider, consumer
pin, stable version and release remain unchanged; actual native consumer
adoption and physical P4 measurements are still open.

## Dense temporal model registered — 2026-10-22

The [registered model](S6-TEMPORAL-MODEL-EXPERIMENT.md) adds information lost by
peak-only capture: all native causal energy-novelty values, including weak and
subthreshold events. It proposes a bounded two-path/128-tempo-state recurrence
with variable beat intervals over up to three consecutive S6 windows. It does
not rerank the old C top three, revive their rejected continuity models or
collapse same-period phase alternatives before measuring ambiguity. The
[JSON protocol](S6-TEMPORAL-MODEL-PROTOCOL.json) binds exact baselines, parameters,
resource caps, scoring rules and zero-break external-development gates.

Implementation is deliberately staged: (A) bounded native dense capture and
unchanged-output checks, (B) a label-blind host model with synthetic tests, (C)
one ordered ASAP then Ballroom development attempt, stopping at the first
failure. Only both passing corpora allow an exact opt-in native selector.
Meter/downbeat must later be measured on its actual grid; they are not inferred
from a timing oracle. Holdouts and the fresh DJ pool stay outside this probe.

This checkpoint registers and verifies the experiment only. All processing,
runtime, test-driver and scorer code and the retained analyzer binary remain
identical to the Ballroom checkpoint; no candidate accuracy, native test rerun,
resource improvement or physical P4 evidence is claimed. Exact source snapshot,
registration/source/config hashes and baseline bindings are archived externally
under `D:/AI/LIBAPTA/outputs/rust-s6-temporal-registration-20261022/` and its
documented private WSL counterpart.

Continued by the stage A capture checkpoint below. Keep selection, publication,
provider, consumer pin, release and stable version unchanged until the registered
gates justify a later step.

## Native dense capture complete — 2026-10-22

The [stage A checkpoint](S6-DENSE-TRACE-CHECKPOINT.md) implements opt-in complete
native energy-novelty capture before peak filtering, with source coordinates,
startup context, partial-bin geometry and independent dense completeness.
Runtime `novelty-dense` adds only the dense field to ordinary novelty JSON and
exports exact native f32 values. A missing bin invalidates capture; peak-list
overflow does not erase a complete dense array. The array is caller-owned and
the actual Session path remains allocation-free. Additional record storage is
4104 host bytes, below its registered cap; no P4 stack/placement claim follows.

Both exact forty-source development preparations complete 480 windows and
449991 dense bins. All 240 old ordinary files are byte-identical to their
retained baselines; all eighty dense-stripped outputs reproduce ordinary
novelty. Capture retains 109812 positive values <=0.20 without changing DSP.
No holdout/fresh audio, new conversion, selector, label scoring or FINAL output
is involved. Earlier timing accuracy and confidence limitations remain intact.

Final exact-source verification passes 289 default / 328 all-feature tests per
debug/release, 47 non-trace / 48 event-only focused tests, 66 focused native
AddressSanitizer tests, 23 Python release checks and seventeen protocol/oracle
checks with instrumented native execution. Rustfmt, Werror Clippy, no-default
library compilation and allocation checks pass. Python/prebuilt std remain
uninstrumented; full C/product/P4 matrices are not rerun. Retained source,
protocol/data/binary hashes, reports and logs are external under
`D:/AI/LIBAPTA/outputs/rust-s6-temporal-trace-20261022/` and its documented WSL
counterpart. Changes stay local on `rust-rewrite`, without commit/push.

Continued by the host checkpoint below. Keep the rejected oracle and thresholds
frozen, formal holdouts/fresh DJ inputs closed, and production defaults, consumer
pin, version and release unchanged.

## Temporal host model synthetically verified — 2026-10-22

The [stage B checkpoint](S6-TEMPORAL-HOST-CHECKPOINT.md) implements a label-blind
module over complete native dense observations, with no corpus-analysis CLI.
It retains the registered two-best paths in every tempo cell, compares complete
extended sequences for ties, preserves distinct phases, fits source coordinates
with integer-rational least squares and emits the exact rounded/Q32 grid.
Shared source budgets enforce the registered numeric/RSS/time caps; resource
failure is an operational veto, never a fallback. No native selector or meter
is implemented or adopted by this step.

Thirteen new tests pass, including a separate exhaustive path enumerator and a
six-window 5625-bin synthetic source with weak pulses and one missing beat.
The third target matches the independently specified 272-bin lattice, including
the missing beat's ordinal; first/last targets nevertheless choose approximately
double tempo. This boundary-alias limitation is documented, not tuned away or
silently counted as six successful grids. The source uses 20.22 seconds of its
120-second shared budget and 10080960 bytes peak numeric buffers; the complete
test process uses 38996 KiB maximum RSS. These are synthetic host measurements.

Twenty-three existing Python protocol/scorer regressions also pass against the
unchanged native diagnostic binary. All compiled Rust/native processing and
scorer hashes match stage A; its 289/328 tests and 66 focused sanitizer results
remain historical evidence, not a rerun for this Python-only model. Exact
source, model/test/config/native-binary and synthetic result identities are
external under `D:/AI/LIBAPTA/outputs/rust-s6-temporal-model-20261022/` and its
documented WSL source snapshot. Changes remain local on `rust-rewrite`.

Next: stage C, freeze candidate and trace identities and run all forty registered
ASAP development sources with the unchanged dense-reference scorer. Only if all
frozen gates pass may Ballroom development follow. Any failed corpus stops the
attempt without parameter rescue; holdouts, the spent DJ set and fresh acceptance
audio remain outside this experiment. Native same-grid meter/downbeat, consumer
adoption, physical P4 and FINAL qualification remain later gates.

## Fixed neural references measured — 2026-10-22

The [measured comparison](NEURAL-REFERENCE-RESULT-20261022.md) completes the
research recommendation on 100 hash-bound GTZAN development sources. Beat This!
final0 scores beat/downbeat F1 89.83%/78.55% and passes all four registered
event/continuity gates. Original BeatNet scores 74.22%/45.26%, fails all four,
and its proposed port is rejected. Both frozen model runs and all saved event,
projection and scorer records are retained externally, alongside failed
operational preparations and the exact clean source snapshot.

Beat This!'s constant-grid projection improves joint-correct windows from
47 to 187/401 complete references but breaks two previously correct cases.
It is a host reference, not a promoted detector. Next: separately register the
event-to-APTA representation audit described at the top of this document before
another model/backend implementation. Keep confidence calibration, independent
transfer, fresh acceptance, native consumer and physical P4 gates open.
