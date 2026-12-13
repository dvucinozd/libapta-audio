# S364 • WAV and MP3 clock calibration

Keep S341 unchanged. Compare like time origins before diagnosing phase.
This is synthetic calibration and a retrospective S356 sensitivity check.
There was no board, training or formal acceptance run.

## Known events

At ed16cac the [generator](../../tools/apta_s364_clock.py) rendered
96 s stereo PCM16 with 192 attacks, starting at 200 ms, spaced 500 ms
apart and accented every fourth beat. Each sample rate uses the same
source WAV for its three MP3 variants. FFmpeg 6.1.1 libmp3lame encoded
CBR 320k, VBR q2 and CBR 320k without the Info/Xing frame. The S341
host path received decoded 48 kHz stereo PCM16. Correlate three seconds
of PCM starting at seconds 10, 34, 58 and 82 against the matching WAV
over ±100 ms. All four estimates agreed per file. A separate FFmpeg
fixed-point MP3 decode reproduced the delays with the same demuxer.

Rekordbox 7.3.0 analyzed exactly eight files using the local import
settings. Match both DAT and EXT paths to fixture names. All eight
PQTZ grids contain 192 beats at 120 BPM with the first event numbered
one. All eight S341 outputs contain 192 beats at 120 BPM. The repeated
host run matched all stored fields. Values below are milliseconds from
the source WAV clock. S341 reports median phase over all grid events.

| Encoding | PCM delay | S341 phase | PQTZ phase | PQTZ first beat |
|---|---:|---:|---:|---:|
| WAV at either rate | 0 | -8 | -1 | 199 |
| 44.1 kHz CBR and VBR | 0 | -8 | +24 | 224 |
| 48 kHz CBR and VBR | 0 | -8 | +22 | 222 |
| 44.1 kHz CBR without Info | 25.0625 | +24 | +24 | 224 |
| 48 kHz CBR without Info | 23.0208 | +24 | +22 | 222 |

PQTZ stays on the same MP3 clock in both header conditions.
The encoder and decoder chain retains 1105 native samples of latency
when gapless information is absent. FFmpeg compensates it for the
tagged fixtures. Rekordbox MP3 grid times correspond to the uncompensated
clock within about 1 ms. The internal Rekordbox implementation is unknown.
Relative to decoded audio, S341 leads by 8 ms on the WAV and compensated
inputs and stays within 1.1 ms on uncompensated inputs. No general
phase correction follows from this one rhythm.

PWV3 lag relative to PCM was zero on WAV, +3 frames on compensated
MP3 and -1 or zero without Info, consistently across all quarters.
A frame is 6.67 ms. Waveform lag is an approximate proxy for grid origin.

## Transfer

The [packet probe](../../tools/apta_s364_transfer.py) freezes one
diagnostic translation before replay. Add the rounded first packet
skip duration to S341 predictions. Keep the S356 scorer, original
labels, duration, delivery and all scores separate. Of 52 published
MP3 grids, 33 reported 1105 samples at 44.1 kHz, 15 reported 1105 at
48 kHz and four reported zero. One failure became a pass, all 43
original passes survived, eight failures remained and joint passes
stayed at eight. The earlier PWV3 diagnostic recovered four.
Three of those recoveries need further investigation. Their waveform
lags were 47–53 ms despite 25 ms packet trimming. A fourth high-lag
recording already passed. Do not infer extra padding solely from a
waveform match. Keep the original 43/52 control.

Next compare frame layout and decoded sample origins of those four
recordings with matched passing controls. Check the same PCM exported
as lossless WAV before attributing residual differences to S341.
No thresholds, source recordings or existing Rekordbox grids changed.

## Reproduction

Use the S363 private WSL environment, one worker, 3 GiB VM and
90 s per subprocess. From an empty private folder run the following
with tools set to the absolute checkout tools directory and base
set to the private rust-rewrite archive.

```bash
python "$tools/apta_s364_clock.py" "$base" --generate
# Import only import/ in Rekordbox. Copy matching DAT and EXT files
# to refs/<full-audio-filename>.DAT and .EXT after analysis.
python "$tools/apta_s364_clock.py" "$base" --refs refs
python "$tools/apta_s364_transfer.py" "$base" >transfer.log
```

Local outputs/s364-origin contains the protocol, beat indices,
fixtures, reference copies and measured JSON. Reject changed inputs.
Do not regenerate into an existing directory.

| Artifact | SHA-256 |
|---|---|
| protocol.md | 6f6a2b8d467191e238c820e439568094178f58193df1223e06057f2328ca6366 |
| files.json | 344c7da48b8bc93971da14984d884ce2b6a2d125e606df4ebcf530cf02fae330 |
| host.json | d9842ebc9ebfbd9930a84061574cf31ebf5632dbee5067d16a38c00572199b26 |
| comparison.json | e28d21c585741eed4926f0b20d1d7cbf427346bff641ca78bc054b405978766e |
| transfer.log | 9e1ac4d33a4bf1020bd0320d993784116f577ac4b65e784df8fddfb984db62a4 |
