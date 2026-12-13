# S365 • Paired clock audit on four recordings

Keep S341 and the original S356 scores. Use matched PCM references for
development and flag disputed bar positions for independent annotation.
Do not globally shift predictions. This study selected the four largest
PWV3 lags from the 52 emitted grids, including one passing control.

## Result

Rekordbox 7.3.0 analyzed 20 local test files. All four repeated MP3s
reproduced the historical quarter medians. Direct FFmpeg stereo S16
48 kHz WAV payloads matched the historical PCM hashes and reproduced
every S341 delivery. All eight WAV waveforms (44.1 and 48 kHz) matched
PCM at zero lag in each quarter at 150 Hz resolution.

| Rekordbox reference for unchanged S341 output | Passing grids |
|---|---:|
| Original MP3 | 1/4 |
| Original MP3 packets with regenerated header | 1/4 |
| Audio packets only, untrimmed | 1/4 |
| Direct 48 kHz WAV | 3/4 |
| Native 44.1 kHz WAV | 4/4 |

The four WAVs at native rate have beat F1 of 0.930, 1.000, 1.000 and
0.988 in fixture order. The existing threshold also requires at least
0.70 in every quarter. These comparisons change the reference while
holding S341 fixed. They do not measure a gain on independent songs.

## Localization

* All four original MP3s advertise a skip of 1105 samples at 44100 Hz
  (25.06 ms). With metadata and the Info/Xing frame removed, the raw
  MPEG audio packets decode to exactly the native PCM after skipping
  those samples and cropping the end. Their Rekordbox PWV3 delay is
  three or four frames versus seven or eight for the original.
* Removing the non-audio wrapper moves PWV3 by exactly four bins in
  every quarter on all four songs. MP3 grid times move by quarter
  medians of 24–26 ms, consistent with one 1152-sample frame (26.12 ms).
  This localizes an additional offset to how the MP3 representation
  enters Rekordbox. The internal decoder and specific metadata field
  remain unknown. Regenerating the header alone moved two grids by
  26 ms and left two unchanged despite identical audio packets, trim
  and PCM. This is insufficient to infer a universal header rule.
* A diagnostic 51 ms shift (1105+1152 samples rounded) against the
  original MP3 references gives four passing grids on these selected
  songs. It is not a production correction. The [S364 controls](S364-CLOCK.md)
  already show different offsets on other files.
* One recording yields 119.92 BPM on MP3, 120.00 on native WAV and
  120.38 on 48 kHz WAV. The WAV waveforms agree in time. The differing
  fitted periods introduce drift that a translation cannot remove.
  On the passing MP3 control, changing to WAV also changes the bar
  assignment by one beat. The original joint pass is lost. No claim
  is made that either reference supplies the true musical first beat.

## Reproduction and limits

Base d15079f, frozen [S341](S363-AUDIT.md), WSL private environment,
one worker, 3 GiB VM, 90 seconds per subprocess. Use a fresh private
directory with the absolute tools and archive paths from S364.

1. Run `python "$tools/apta_s365_pairs.py" "$base" --prepare`.
   Import only import/ in Rekordbox and copy matched reference pairs
   to refs/<audio-filename>.DAT and .EXT. Run again without --prepare.
2. In remux/ create one file per MP3 named <stem>-copy.mp3 using
   `ffmpeg -i "$src" -map 0:a:0 -c:a copy -map_metadata -1 "$dst"`.
   Import and collect as above. Run the pairs script with --remux.
3. Run `python "$tools/apta_s365_native.py" "$base" --prepare`.
   Import native/ and collect as above. Run again without --prepare.
   The native WAV is exact at 44.1 kHz. Quantizing to S16 before
   resampling can change samples versus direct 48 kHz output. An
   initial preparation stopped on that check before import. The
   final run checks exact equality at each native rate separately
   and reports intermediate rounding differences (RMS under 0.58
   S16 units, maximum 773). The first 48 kHz WAVs remain unchanged.

The remux and native controls were exploratory follow-ups. No training,
hardware run or label changes. Private evidence in outputs/s365-clock.

| Artifact | SHA-256 |
|---|---|
| results.json | 4fbb41f42cba5987493edb1bcbcf8274bd96e5d5582195de3ae4ee45322ee981 |
| remux.json | a15dd74a288b97ae1e95ef2e7eb901926909c8fe0bdc7495898a4520da4ff388 |
| native.json | 8cc3c8f7245c673602310cb064edeabfd28fae5a0ee34245d4a3bac2299c9b3d |
