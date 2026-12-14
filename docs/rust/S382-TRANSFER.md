# S382 frozen S381 transfer on game music

Host only. Parent b5a5907. The question is whether the unchanged
[S381 rule](S381-BPM.md) recovers missing final BPMs without adding
wrong or ungradable results outside its development collection.

## Scope fixed before capture

Use all 112 MIDI files in the [Freedoom 0.13.0 source](https://github.com/freedoom/freedoom/releases/tag/v0.13.0)
in sorted archive order. Render complete arrangements with FluidSynth
2.3.4 and TimGM6mb, no reverb or chorus, 48 kHz stereo PCM16.
Retain 60 to 600 seconds inclusive and only the first exact PCM copy.
Reject exact PCM overlap with S381, S356, S350 and the 59 prior in-range
DJ controls. No known prior use of this collection in the experiment.
Hash checks cannot exclude covers, alternate renders or related works.
This tests new arrangements with a common synthesized timbre. It cannot
establish transfer to recorded DJ music or perceptual beat level.

Require byte-identical output from the S341 control and instrumented
S380 harness for every retained WAV. Bypass existing deliveries. Run
the Python tracker on native envelopes and the frozen Rust S381 binary
on abstentions. Freeze decisions before reading MIDI clocks for scoring.
A supported clock requires type 0 or 1, positive PPQ, at least 16 quarter
notes, one explicit positive tempo from tick zero without changes and
duration within five seconds of the WAV. Score notated quarter-note BPM,
half and double with 1% relative tolerance each. Report the plain path
median on the same abstentions. Require at least one correct addition,
zero wrong or unsupported additions and no changed publications.
No tuning, training, formal holdouts or firmware changes.

## Reproduction

Use the S381 private base, previous binaries and verified DJ output tree.
Use an empty private directory with the tag ZIP as source.zip. Set synth
to the FluidSynth executable and tools to the checkout tools directory.
One worker, 3 GiB VM, 90 seconds per subprocess and 1800 seconds per stage.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s382_capture.py" "$base" "$outputs" "$synth" source.zip capture.json > log
timeout 1800 python "$tools/apta_s382_score.py" source.zip capture.json "$(tail -1 log)" scores.json
```

## Decision

Transfer gate failed. No verified gain. Keep S341 and do not port S381.
Five duration exclusions left 107 unique WAVs with identical control
outputs. No exact prior overlap was found. Only 19 references qualified.

| Group | Total | Supported | Correct | Half | Double | Other error | Unknown published |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unchanged S341 publications | 71 | 17 | 13 | 0 | 2 | 2 | 54 |
| Plain median on missing rows | 36 | 2 | 2 | 0 | 0 | 0 | 34 |
| S381 additions | 6 | 0 | 0 | 0 | 0 | 0 | 6 |

S381 withheld 30 proposals including both supported abstentions. First
veto counts were 14 rank, 13 octave and 3 path. Neither the accuracy
nor the octave error rate of the six additions can be inferred.

## Post-score diagnostic

Of the 88 unsupported references, three changed tempo and 85 exceeded
the duration tolerance. All six proposals were in the latter group.
Re-rendering them reproduced all six PCM hashes. WAV duration exceeded
the MIDI end by 5.205 to 11.655 seconds. Taking the last stereo frame
where either absolute PCM16 sample exceeded 33 puts the endpoint
1.053 to 3.232 seconds after MIDI end. At 328 it was between 0.009 s
before and 1.051 s after. This is consistent with quiet release tails
and padding. Endpoints alone cannot verify internal timing.

Preserve these scores. Separately validate MIDI note-on alignment with
PCM throughout each quarter on this now exposed set before another
transfer. Use a fresh collection for a new independent decision.

118 Python tests passed. Repeated scoring reproduced the private output
byte for byte. Capture took 421.16 s (179132 KiB peak RSS), scoring
9.79 s (64704 KiB). No P4, confidence or release claims.

| Artifact | SHA-256 |
|---|---|
| Protocol | 0adf0de2566c49f0644c6eefed5303e5966a0227ebece96f096a42d0c1d8a822 |
| Private capture | 3b0891dcc9c538fd4f681601eb0ecc9dcdc1e399cbf20fa64509201e09bcede2 |
| Private scores | 95c619b0b5ed8d99291cba6f2b32e286bb8cdd963234537a5386281530f5ef84 |
