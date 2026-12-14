# S392 automatic tempo boundary probe

Parent 1bd9ff3. Use all four S391 sources and pinned S391 scores in
S390 transfer order. Test whether automatic Rekordbox analysis switches
from chart to half rate around 180 BPM on the same recordings. Render
each full PCM at nominal 176, 179, 180, 181 and 186 BPM by assigning
round(48000 * target / chart BPM) Hz then resampling to 48 kHz stereo
PCM16. Speed and pitch both change. No pitch correction, metadata cues,
per-song settings, retuning or reference changes. Import only the 20 new
WAVs together. Freeze the manifest before collection.

Use S389 DAT/EXT and waveform checks with exact rendered PCM hashes.
Compare against the actual scaled rate and half of it within 1%,
retaining neither and unknown. Require all four to switch from full
at 179 to half at 181 with consistent flanks at 176 and 186 to support
a common transition. Describe 180 separately. A failure of this pattern
cannot exclude a ceiling. Any supported full rate measured above 180
contradicts a strict output ceiling at 180. No claim about listener
preference or exact UI settings. Preserve partial runs on integrity
failure and retry only after repair. One worker, 3 GiB VM, 90 s child,
1800 s stage. Host only. Keep per-track data local.

## Result at 2da8e47d70b7f5442210d806028d45b925deb5da

Rekordbox 7.3.0 automatically analyzed 20 variants in one batch
(492 to 512 tracks). Saved mode 0 and range 1 as in S391. The UI
did not display numeric limits. No unknown or other rates.

| Target BPM | Full | Half |
|---:|---:|---:|
| 176 | 2 | 2 |
| 179 | 3 | 1 |
| 180 | 1 | 3 |
| 181 | 0 | 4 |
| 186 | 0 | 4 |

Three of four switched between 179 and 181. Only two met the full
flank pattern. One stayed at half throughout and one moved from half
at 176 to full at 179 and back to half at 180. The common transition
criterion failed. All eight above-boundary variants returned half,
consistent with an upper limit but insufficient to prove one. Treat
S391 agreement as range-sensitive. Keep the original grades and S341.

All 80 quarter peaks were at zero lag with minimum correlation 0.689.
Maximum speed rounding error was below 0.002 BPM. Repeat scoring was
byte-identical. Synthetic resampling verified 100 impulse positions
within one sample. 155 Python tests passed. Preparation took 38.74 s
(99664 KiB peak RSS), collection 20.15 s (40408 KiB), scoring 7.24 s
(273028 KiB).

Use the S391 environment in a fresh private directory with the original
S390 transfer and S391 output folders. Preserve the manifest printed hash.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
f="$tools/apta_s392_range.py"
m=$(timeout 1800 python "$f" --prepare "$s390" "$s391")
# After automatic analysis of import/
timeout 1800 python "$f" --manifest "$m" --collect "$usbanlz"
timeout 1800 python "$f" --manifest "$m"
```

| Private artifact | SHA-256 |
|---|---|
| Manifest | beb28d9f7572c437c2e7ecef9b91701bc06c66cbf25cd02d0f91706a6f9ead5f |
| Scores | 0502231c7cfd00aa9823365bb3bc6123c1ed917f810a09e80165c623584c6f2b |
