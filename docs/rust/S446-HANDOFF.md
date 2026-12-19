# S446 handoff after the 2026-12-18 review

**Completed 2026-12-19.** See [S446 results](S446-AUDIT.md). Original plan follows. Resume on libapta-audio rust-rewrite. Companion
firmware lives in ruzina-apta on codex/apta-progressive-preview. Keep
the separate Ruzina project untouched.

## Where we stopped

- [S445F](S445F-FOUR-BOOTS.md) is the WAV performance control. Measured
  firmware 65082036, companion report 257a2597, library review 46d0925.
  All 12 draws met 60 s. One WAV 02 draw took 52.310 s. Keep the 52 s
  gate open and defer optimization. All four returns to s312 were verified.
- The four boots reused three RAM controls. Matching hashes establish
  regression parity. They do not establish accuracy on unseen music.
- [S341 replay](S363-AUDIT.md) is the frozen musical baseline. The
  [beat-only policy](S432-BEATS.md) suppresses native meter and beat
  ordinal in both banks. Meter and downbeat are still required by
  [the product scope](PRODUCT-SCOPE.md).

## First session tomorrow

1. On the host, inspect the S363 manifest and [S429](S429-DJ.md) capture
   and scoring scripts. Verify the frozen inputs and build identities.
   Reuse only exposed development data. Leave reserved holdouts closed.
2. Reproduce the baseline on the 59 eligible DJ songs and 119 S356
   songs separately. Check against S429 before comparing the current
   publication policy. Retain all abstentions and report missing inputs.
3. Compare raw inference and delivered outputs per song. Count waveform
   only, BPM without grid, grid without meter, full result and no result.
   Keep unmeasured waveform availability unknown. Report correct, wrong,
   withheld and missing BPM, grid, meter and downbeat separately, with
   denominators for both delivered results and all eligible songs.
4. Verify that beat-only publication preserves BPM, timestamps and beat
   counts. Record losses of correct bars as well as suppressed errors.
   Separate projected DJ timing from DAT event references. Neither cohort
   establishes 3/4 accuracy. Inventory suitable independent controls.
5. Produce a reproducible aggregate report and rank the next work by
   user impact. Keep track-level artifacts private. No DSP tuning,
   firmware installation or COM3 work during S446.

Proposed follow-up is S447 real import combinations and transport checks,
then S448 meter/downbeat evaluation. MP3 and FLAC remain open. After
every future board trial restore signed Ruzina s312 and verify ota_0
keep ESP_OK, expected build, controller, media and idle decks.
