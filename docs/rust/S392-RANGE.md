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
