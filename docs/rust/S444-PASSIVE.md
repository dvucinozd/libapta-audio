# S444 passive cancellation on JC1060

[Companion verifier and records](https://github.com/dvucinozd/ruzina-apta/blob/bd6b3fb2cb1d31f5d6cc70c99ca8d4cbc749e085/docs/reviews/2026-12-17-apta-passive.md).
Source 35df5ca1ad2e6a015e43aa3eb4e622b23ee75155, version s444-apta-live.
Build with S443 tooling plus --apta-clean --apta-passive --defer-uac-log
--live-uac-resources. Run verify_clean.py with --passive. This is a
distinct image from S443. No title triggers, injected transport, panel
scenario or DSP changes. Web Remote issues PLAY while USB 2 plays key
19 on the opposite deck. Timings start at accepted requests. Playback
was checked by position, without optical or listening confirmation.

| Boot | Analysis deck | WAV 01 s | WAV 02 s | WAV 03 s | Mixer samples | Packet errors before / after |
|---|---:|---:|---:|---:|---:|---:|
| Initial | 1 | 50.301920 | 51.157049 | 50.457414 | 54 | 0 / 0 |
| Repeat A | 2 | 50.525090 | 51.077371 | 50.467131 | 59 | 0 / 0 |
| Repeat B | 1 | 50.454845 | 51.007685 | 50.292567 | 61 | 1 / 1 |

Deck 1 order 01/02/03, deck 2 order 03/01/02. Every full music draw
matched S433 fingerprints (136.98 BPM and 1369 beats, 123.10 BPM only,
126.00 BPM and 1260 beats). Every boot preserved the imported 3/4
control and retired the superseded 01 without a stale final. No
workload counter growth, watchdog or mixer underrun. Minimum recorded
internal heap 54260 bytes, PSRAM 10257320 bytes. During stopped OTA
packet errors rose again. Never include these in playback counts.

Worker events 181/182/183/184 give last block start, accepted PLAY,
last block end and worker retirement observation on a wrapping clock.
An interval spanning PLAY includes possible preemption. The last
timestamp precedes reporting and deallocation. Event 89 independently
records remaining read time. Owner release and local panel removal
are events 81 and 84. None substitutes for worker evidence.

Initial 1.3/1.9/2.4/3.2 s delays after BPM left six of eight PLAYs
without worker evidence. Retain as incomplete. Both repeats used
4.2/6.1/8.4/10.7 s for 03/01/02/03 on each side. All 16 have worker
receipts, 12 inside a block, 15 during reads. Four blocks ended before
PLAY. Max remaining PCM 14.283 ms, read 13.145 ms, retirement 42.650 ms,
owner 13.314 ms and local clear 28.095 ms. Across all three boots
the worst local clear was 44.772 ms. All 39 measured preview pairs
arrived by 1.498 s. Finalization-phase cancellation and simultaneous
page changes were not targeted on this build.

Run tools/verify_passive.py on the private root containing 1, 2, 3,
recovery and recovery3. Both repeated workloads met the gates. Overall
exit 1 retains an aborted stopped return on repeat B. The initial
return also aborted. Wi-Fi disconnected on those two transfers.
After reset each separate recovery verified the exact candidate and
restored signed Ruzina s312. All three returns confirmed ota_0 keep
ESP_OK, Dec 15 2026 02:37:31, DDJ-FLX4, both media ready and decks idle.
No OTA changes. Target build and Clippy passed. Rust host 263 passed,
one ignored. Python 36 passed. No production qualification.

## SHA-256

| Artifact | Digest |
|---|---|
| Application | 8221cec352633d44a2377430992516838975dc78364aea141f07f7d12e4ce98d |
| Signed bundle | a692fa7259508a3c0fa0b237f2e2d0e9f019ad2f70eae33d95aea12c66213ca6 |
| COM3 1 | 61394d3dfffb6f50bc7c04d86d87531550690044d617eeaa04d01ccb324eafaa |
| COM3 2 | 3e9ca08b0d83da3a8cb1a43e0dff53d9e79155da835b4762e27328d976005c9c |
| COM3 3 | 82d96bb4cfa2d4e3f9cdb5d964c18cbaf0866f94d3438d9d3c4e30ff172157af |
| COM3 recovery | 793cc2e80bc639dda8f7bbe53af7cf947091ff3d54130ee219f47a764c6e872d |
| COM3 recovery3 | 4c0bb1a2462ee0219564896840d791910a0f0768bf3e9d9121cb2e55feff266c |

## S445

Implement a bounded full-track waveform on the existing PCM pass.
First verify host coverage at both sample rates with impulses at the
start, middle and end. Keep the eight-second preview provisional.
Preserve imported waveform and grid priority independently. Avoid
redundant grid computation where the current generation already has
a valid imported grid. Check cancellation, publication lifetime and
memory. Keep S341 musical decisions fixed and always restore s312.
