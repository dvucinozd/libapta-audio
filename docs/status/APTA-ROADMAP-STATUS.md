# APTA development roadmap status

- **Current completed stage:** S9 — APTA 1.0
- **C 1.1 development line:** `1.1.0`; tempo/grid ensemble and calibrated confidence accepted and integrated (2026-08-25); the independently verified final DJ attempt is formally rejected, so remaining gates are a passing replacement candidate/corpus, physical ESP32-P4 measurements, and the release freeze
- **Native Rust continuation:** [S447](../rust/S447-USB.md) verified real USB import precedence on JC1060 P4 v1.3 using the experimental legacy path. [S446](../rust/S446-AUDIT.md) measured musical coverage. [S448](../rust/S448-PULSE.md) audited 14 disagreements. [S449](../rust/S449-ANCHORS.md) closed the DJ phase check without changing S341. [S450](../rust/S450-METER.md) measured meter and downbeats separately. [S451](../rust/S451-GRID.md) traced triple-meter grid loss to early tempo selection on short clips. [S452](../rust/S452-PRIOR.md) rejected removing the tempo prior. [S453](../rust/S453-PEAKS.md) found insufficient 3/4 coverage with three weighted peaks. [S454](../rust/S454-PULSE.md) found no common octave or bar error on steady 3/4 misses. [S455](../rust/S455-LOCATIONS.md) located raw reference peaks on 13 of 16 supported 3/4 misses. [S456](../rust/S456-RANK.md) rejected weighted ranking at raw peak locations. [S457](../rust/S457-HALVES.md) closed half-clip persistence for ranking. [S458](../rust/S458-INVENTORY.md) found chart proxies and an unresolved 3/4 audio binding gap. [S459](../rust/S459-SUPPLIED.md) replayed two supplied recordings with no final BPM. Alignment remains unverified. [S460](../rust/S460-LOCAL.md) found limited phase continuity despite stronger local pulses. [S461](../rust/S461-PHASE.md) improved internal phase agreement on one supplied track. [S462](../rust/S462-DJ.md) gained one internal comparison across 57 DJ tracks. [S463](../rust/S463-ADVANCE.md) improved beat-count prediction on 34 performances. [S464](https://github.com/dvucinozd/ruzina-apta/blob/c42856e2b0080f5787cafbf20d48d2674d135bf2/docs/reviews/2026-12-20-apta-mp3.md) verified host MP3 parity with playback PCM. [S465](../rust/S465-RATE.md) traced sample-rate sensitivity to phase selection on S365 04. [S466](../rust/S466-RECOVERY.md) rejected interpolated phase recovery. [S467 MP3 owner](https://github.com/dvucinozd/ruzina-apta/blob/72b11e05704e005ca9700f74b724909924b87ef9/docs/reviews/2026-12-20-apta-mp3-owner.md) passed host checks. [S468 MP3 on COM3](https://github.com/dvucinozd/ruzina-apta/blob/481e3863ccf5c4e9907069ee87f2186f98f63ab3/docs/reviews/2026-12-20-apta-mp3-com3.md) reproduced 01 on the board. Tracks 02 and 03 missed the 60 s gate. [S469 MP3 profile](https://github.com/dvucinozd/ruzina-apta/blob/5086b2a0b7bb2ffae0b494d95d5642b63bf788b7/docs/reviews/2026-12-20-apta-mp3-profile.md) confirmed deadline expiry and cancellation during a live read. [S470 MP3 seek index](https://github.com/dvucinozd/ruzina-apta/blob/9445cd9d287ef8c2025bd85418bd08de1bded773/docs/reviews/2026-12-21-apta-mp3-index.md) met 60 s on all three idle controls. With playback, 02 and 03 still expired. [S471](https://github.com/dvucinozd/ruzina-apta/blob/631461222a20118ce87a9d209c4e462ccf434deb/docs/reviews/2026-12-21-apta-mp3-throughput.md) measured 184 of 600 seconds with playback at 16 advances. [S472](https://github.com/dvucinozd/ruzina-apta/blob/47c1097d8115d34636c3aba0490cda875daa76ce/docs/reviews/2026-12-21-apta-sequential.md) removed MP3 analysis seek snapshots. The 60 s gate remains open. [S473](https://github.com/dvucinozd/ruzina-apta/blob/af00a081b9befa847d04929cf5e91f6fbec8eaa4/docs/reviews/2026-12-21-apta-codec.md) isolated 10.83x codec but 3.16x overall without DSP on playing 05. [S474](https://github.com/dvucinozd/ruzina-apta/blob/fc85c3e60d79fb5b39f390cdd4e8ebde60374c95/docs/reviews/2026-12-21-apta-index-reuse.md) reached 232.78 s of 600 s with playback and full DSP. [S475](https://github.com/dvucinozd/ruzina-apta/blob/e8aaac5da3f498c35fc01a287ae231ecd9e3945e/docs/reviews/2026-12-21-apta-partial-seek.md) found exact PCM but linear seeking with partial CBR indexes. [S476](https://github.com/dvucinozd/ruzina-apta/blob/626d8bf7ffc6a52ff41593198e9f6e72b9a25aa4/docs/reviews/2026-12-21-apta-prefix-seek.md) matched all 54 host seeks. [S477](https://github.com/dvucinozd/ruzina-apta/blob/7c297cdc63778c7e7fb1726a77380104aca6986d/docs/reviews/2026-12-21-apta-p4-seek.md) found 45.481 s for an uncovered jump and delayed replacement. Both boots restored s316. [S478](https://github.com/dvucinozd/ruzina-apta/blob/77aad9c05040c47588b66fc073ba938b7c775406/docs/reviews/2026-12-21-apta-owner-preemption.md) verified both replacements and reduced the long jump to 11.160 s. [S479](https://github.com/dvucinozd/ruzina-apta/blob/1bc650ba2e4eb212c0620fc0d4793f32499d6a38/docs/reviews/2026-12-21-apta-demand-ranges.md) reduced the 05 jump to 8.605 s with 32 KiB reads. [S480](https://github.com/dvucinozd/ruzina-apta/blob/bd19085d7bc2b251b14c75bb4d1f32f963c7dc6e/docs/reviews/2026-12-21-apta-seek-cost.md) attributed 43–44% of distant seek time to gaps between ranges. [S481](https://github.com/dvucinozd/ruzina-apta/blob/f05859edd443bca6f5fb36dd3b650186c9cfb7f7/docs/reviews/2026-12-21-apta-turn-gaps.md) measured 51–53% of gap time waiting for audio windows and 38–41% serving the playing deck outside its wait. [S482](https://github.com/dvucinozd/ruzina-apta/blob/42ab00385a2b1ce827bae39ab93d193d800d7ec5/docs/reviews/2026-12-21-apta-post-read.md) moved the guard after demand reads. Both passes improved on S481 by 3.10–5.57% on 02 and 7.46–7.94% on 05. [S483](https://github.com/dvucinozd/ruzina-apta/blob/df956f893433676ff76ed332cc37bca2c48b1c3b/docs/reviews/2026-12-21-apta-analysis-budget.md) measured 406.00/223.37 s idle/playing of 600 s at expiry. Decoder and PCM ingestion alone achieved 8.13x/6.16x. [S484](https://github.com/dvucinozd/ruzina-apta/blob/7bbc098caed7a6117ef21776e30df090f6fcd1b9/docs/reviews/2026-12-21-apta-direct-pcm.md) verified typed MP3 consumption on host. Synthetic feed time fell 48.57–50.63%. [S485](https://github.com/dvucinozd/ruzina-apta/blob/6c64228a0cfd0c83e08eb46f35475cdcb50f1feb/docs/reviews/2026-12-21-apta-p4-direct.md) reduced P4 ingestion time per frame by 37.93–40.34%. With playback 02/03 finished within 60 s but 05 reached only 246.13 s. [S486](https://github.com/dvucinozd/ruzina-apta/blob/e5c39224740725506d9e4b301e5047e33002607c/docs/reviews/2026-12-21-apta-late-play.md) measured six late PLAY drains within 5.036 ms on S486b. Inner phase cancellation passed on host only. [S487](https://github.com/dvucinozd/ruzina-apta/blob/61974c773ec33802876e34377efb89380defb4e6/docs/reviews/2026-12-21-apta-correlation-play.md) verified mixer PLAY during correlation on P4 with 0.339/1.073 ms drains. The 03 control expired. [S488](https://github.com/dvucinozd/ruzina-apta/blob/2dbdd53701de3368bebe83168eed30ca18816194/docs/reviews/2026-12-21-apta-core-budget.md) measured 57%/12% idle on cores 0/1 during 05 playback testing. The codec used 87% of decoder CPU. [S489](https://github.com/dvucinozd/ruzina-apta/blob/fb9e9589dcbc955650c2c17aea946f91ee555fe1/docs/reviews/2026-12-21-apta-mp3-preview.md) delivered four early MP3 waveforms within 3.074 s. Provisional BPM rejected. 03/05 still expired. [S490](https://github.com/dvucinozd/ruzina-apta/blob/ffc375bb9569407901cff92a96fe4e768ef18ef9/docs/reviews/2026-12-21-apta-codec-iram.md) moved six codec functions to IRAM. 01–03 passed 60 s and 05 reached 314.54 s (+30.45%). [S491](https://github.com/dvucinozd/ruzina-apta/blob/69e6d9ff9748b78c994293c44e37125fc1ff5b27/docs/reviews/2026-12-21-apta-host-handoff.md) matched all six host inputs but took 2.02–2.29 times serial time. Reject the per-block FIFO. [S492](https://github.com/dvucinozd/ruzina-apta/blob/54467c212065b116f0255e71ccb1e56ee70f0501/docs/reviews/2026-12-21-apta-batch.md) matched all six inputs but batching took 24.3% longer than serial on 05. Stop queue trials. [S493](https://github.com/dvucinozd/ruzina-apta/blob/b973acb4d70c3169f2ce3fff06438514d137f18e/docs/reviews/2026-12-22-apta-mp3-cost.md) reconciled four archived loads. Decoder and ingestion alone took 117.55 ms/audio s on playing 05. [S494](https://github.com/dvucinozd/ruzina-apta/blob/b2ac2972906a6230763ef4c9110bd355095fc8cc/docs/reviews/2026-12-22-apta-iram-cpu.md) measured 315.85 s playing in 60 s with CPU instrumentation. Codec took 86.7% of decoder CPU. Profile codec and ingestion stages on host next. Keep S490. Signed s316 restored. Native bar numbering and release qualification remain open. See [current board policy](../rust/MIGRATION.md) for s316.
- **Stable specification:** APTA 1.0
- **Stable public API:** 1.0.0
- **Maintained package:** 1.0.1
- **Stable container:** version 1
- **Stable shared ABI:** SOVERSION 1
- **Current release tag:** `v1.0.1`
- **First stable tag:** `v1.0.0` (immutable)
- **License:** Apache-2.0

## Status summary

| Stage | Status | Release boundary |
|---|---|---|
| S0 — Foundation | Complete | Project, terminology, governance, contribution, licensing and security foundations |
| S1 — Portable core API | Complete | Push/pull PCM, bounded processing, cancellation, immutable results, static workspaces and result slots |
| S2 — Waveform Profile | Complete | Overview/detail waveform, coverage, focus scheduling and WOVR/WDTL |
| S3 — `.apta` container | Complete | Canonical container version 1, CRC32C and hardened parser/writer |
| S4 — Tempo and local grid | Complete | BPM candidates, confidence, locking and TEMP/LGRD |
| S5 — Reference desktop tools | Complete | Native file/WAV adapters and analyze/inspect/validate tools |
| S6 — Global grid and dynamic tempo | Complete | GGRD/REVN, segments, explicit beats and immutable revisions |
| S7 — ESP-IDF port | Complete integration | ESP-IDF 5.5.4/6.0.2 component and retained firmware-build evidence |
| S8 — Windows platform | Complete integration | Native Windows adapter, tools and Linux/Windows interchange |
| S9 — APTA 1.0 | Complete | Stable specification, API/ABI, container, packages, conformance, interoperability, security campaign and release publication |

## Post-release repository quality

- **P10:** complete — APTA 1.0.1 documentation and release coherence.
- **P11:** complete — quick-start examples, repository UX and contributor onboarding without changing the stable contracts.
- **P12:** source complete, owner setting pending — security automation and immutable workflow dependencies are present; GitHub dependency-graph activation is still an owner-side setting.
- **P13:** source complete, publication pending — deterministic standalone ESP-IDF component packaging and guarded registry publication exist; first publication requires a later exact stable tag and owner credentials.

## APTA 1.0 claims

The stable profiles remain `WAVEFORM-1.0`, `ADAPTIVE-WAVEFORM-1.0` and
`CORE-ANALYSIS-1.0`, with optional exact-vector
`+REFERENCE-WAVEFORM-1.0`.

No APTA 1.1 development work changes the meaning of the immutable 1.0 tags or
the maintained `v1.0.1` release.

## APTA 1.1 implementation status

### Native Rust continuation boundary — 2026-10-31

The separate `rust-rewrite` line has audited synthetic HS01–HS06 host components,
the offline telemetry contract/parser, fixed no_std resource probes and a guarded
target adapter. Five clean-source target ELF/map/disassembly variants and their
package audit pass. They are `BUILD_ONLY_LINKCHECK`, `execution_ready=false` and
`NOT_QUALIFIED`; these LIBAPTA probes have not executed on the JC1060.

The owner confirms arrival on COM3. Inherited exact-unit evidence identifies
P4 v1.3, incompatible with the native v3.2 policy and pinned HAL. A passive
console observation and four backup-copy rehashes pass; no LIBAPTA firmware
was flashed or probe run. See the [arrival checkpoint](../rust/PRODUCT-BOARD-ARRIVAL-20261031.md).
The [separate legacy probe/telemetry contract](../rust/PRODUCT-LEGACY-IDF-PROBE-PROTOCOL.md)
is registered. Next is its implementation and disarmed build-only package, using
the reviewed consumer legacy platform architecture. The original
native guards and frozen telemetry V1 remain unchanged. Qualified arming/transport, repeatable complete
trial scheduling, numerical verification, resident memory/stack telemetry and
asynchronous cancellation remain missing. Whole-product resource allowances,
model rights/provenance, a complete trained graph and product activation remain
open. Board arrival alone is insufficient for a product GO.

Use the [board-arrival handoff](../rust/BOARD-ARRIVAL-HANDOFF.md),
[live machine status](../rust/PRODUCT-FIRST-STATUS.json) and
[package result](../rust/PRODUCT-TARGET-ADAPTER-PACKAGE.md).
The C release history and capacity profile below keep their original scope;
they are not measurements of this Rust route or this Guition unit.

### C 1.1 implementation and retained evidence

The `1.1.0` development line now contains:

- extended result/API model for musical key, meter/downbeat and calibrated quality;
- bounded external-result builder;
- deterministic `MKEY`, `MTRD` and `CONF` container sections;
- bounded streaming container I/O;
- relation-aware tempo/grid ensemble implementation candidate;
- pre-registered deterministic confidence-calibration contract;
- native bounded meter/downbeat analysis;
- native bounded global musical-key analysis;
- provisional/stable/final immutable publication regression coverage;
- ESP-IDF 6.0.2 `esp32p4` firmware CI;
- deterministic 30-minute P4 capacity/layout gate;
- frozen final DJ acceptance evaluator and protocol.

The P4 capacity profile covers 86,400,000 frames (30 minutes at 48 kHz), 2,637
overview columns at 32,768 frames/column, 3,072 mutable S6 beat records and two
immutable result slots, for 9,216 resident explicit beat records. Its measured
minimum workspace is 941,216 bytes and bounded result pool is 537,104 bytes,
1,478,320 bytes combined. This is CI/layout evidence, not physical-device
performance evidence.

The detailed current boundary and exact remaining blockers are maintained in
[`APTA-1.1-DEVELOPMENT-STATUS.md`](APTA-1.1-DEVELOPMENT-STATUS.md).
The current private-corpus preparation and manual-review boundary is recorded in
[`APTA-1.1-FINAL-DJ-CORPUS-STATUS.md`](APTA-1.1-FINAL-DJ-CORPUS-STATUS.md).

Native trace evidence on the Ballroom development partition has since shown
that meter/downbeat accuracy is bounded upstream by beat-lattice quality (its
information ceiling is ~9/40 tracks, with production scoring already at that
ceiling), so downbeat candidate work is deprioritized in favour of the
tempo/grid ensemble boundary; see the closing analysis in
[`APTA-1.1-METER-DOWNBEAT-VALIDATION.md`](APTA-1.1-METER-DOWNBEAT-VALIDATION.md).

## What still blocks APTA 1.1 release

- ~~fresh relation-aware tempo/grid corpus qualification~~ — **closed 2026-08-25**: the ensemble passed all five frozen gates on a formal 48-track owner-supplied fresh set (25 -> 29 exact within 1%, zero broken selections, no safety regressions); see [`APTA-1.1-TEMPO-ENSEMBLE-EVALUATION.md`](APTA-1.1-TEMPO-ENSEMBLE-EVALUATION.md);
- ~~fitting and untouched-holdout acceptance of a production calibrated confidence model~~ — **closed 2026-08-25**: the `isotonic-pav-clamped-v1` tempo model (ID 1867860160) passed both calibration gates on a 48-row untouched holdout and is integrated as a bounded static lookup publishing an optional BPM quality record; see [`APTA-1.1-CONFIDENCE-CALIBRATION-PROTOCOL.md`](APTA-1.1-CONFIDENCE-CALIBRATION-PROTOCOL.md);
- independent manually verified >=48-track final DJ corpus passing frozen key/meter/downbeat/grid and high-confidence safety gates — **formal attempt executed 2026-08-25 on the 60-track corpus independently verified by a musician: rejected** (key 25%, downbeat 8.3%, beatgrid 6.7%, grid high-confidence safety 40%; meter passes with reduced evidential weight). The deficit is quantified and dominated by key accuracy and beat-lattice phase; see [`APTA-1.1-DJ-ACCEPTANCE-PROTOCOL.md`](APTA-1.1-DJ-ACCEPTANCE-PROTOCOL.md) and [`APTA-1.1-FINAL-DJ-CORPUS-STATUS.md`](APTA-1.1-FINAL-DJ-CORPUS-STATUS.md);
- physical ESP32-P4 memory/timing evidence when hardware is available;
- final API/ABI/wire freeze, version bump, package evidence, exact release candidate verification, tag and publication.

Until those gates close, `VERSION` remains `1.0.1`; the `1.1.0` branch is not a
stable release claim.

## Known limitations

- no native big-endian release target is available;
- ESP-IDF CI is firmware-build evidence, not physical-device execution;
- POSIX atomic replacement omits parent-directory `fsync()` after rename;
- algorithmic accuracy is not a conformance claim until the corresponding frozen acceptance protocol is passed;
- desktop adapters and CLI tools are source components, not stable exported package components;
- the ESP Component Registry version is not published until a later stable tag is validated and uploaded with owner credentials.

The `v1.0.0` tag remains immutable and `v1.0.1` remains the maintained stable
coherence release until a fully qualified 1.1 release supersedes it.
