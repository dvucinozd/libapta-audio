# S450 · Separate meter and downbeat coverage

Host development only, 50c3d5c. No training, threshold change, new
candidate, device, formal holdout or release claim. Use Christof Weiß et al.,
[Schubert Winterreise Dataset v2.1](https://zenodo.org/records/10839767)
(CC BY 3.0). Both distributed recordings per score are related. Treat
each composition as one group, no train/test split. Earlier S385 source
discovery included a dataset page. No known prior S341 SWD scoring.
Compare exact decoded PCM with S350, S446 and MusicNet S385. Report
remaining overlap limits. No private material or recordings in Git.

Before scoring freeze all complete 60–600 s WAVs from 01_RawData/audio_wav,
both S446 host modes, no imported analysis. Check hashes, geometry, S341
control stdout, beat-only parity and overview. No labels to inference.
Reference inventory inspection found 18 in scope with constant explicit
MusicXML 3/4 or 4/4 (14 and 4). Verify all parts agree where marked.
Require paired performance measure topology, increasing times and contiguous
integer measure starts within audio bounds. Exclude fractional pickup and
terminal markers. Use S369 positive log RMS increments and note attack
correlation within ±1 s, peak >= .10 and absolute lag <=70 ms. No label
shift. Separate unsupported recordings and all-output counts.

For supported performances report raw numerator matches independently of
bar positions. Score raw phase-zero events vs annotated downbeats using
70 ms F1 >= .80, with all four quarters >= .70 reported separately.
Show intersections, abstentions, and published counts. No inferred interior
beats, no claim of joint beat-grid accuracy. If coverage is insufficient,
stop before any meter rule. Report exposed S350 short-clip and S446 full
regressions separately, preserving locked grades and all beat timestamps.
One job, 3 GiB VM, 1800 s/stage, 90 s/decode or analyzer. Stop on integrity
or coverage failure. Retry infrastructure or implementation fixes only.
