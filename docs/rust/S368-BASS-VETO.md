# S368 • Withhold unreliable bar numbering on the host

Keep S341 unchanged. The frozen diagnostic passed its development
screen on previously examined material. It removes some inconsistent
bar assignments without suggesting a replacement first beat. There
are no S367 human votes. Independent transfer and target cost remain
open.

## Results

| Reference group | Before | Withheld | Retained |
|---|---:|---:|---:|
| S356 published meters on 119 songs | 20 | 3 | 17 |
| Passing joint grid and bar check | 8 | 0 | 8 |
| Passing grid but disputed bar | 9 | 3 | 6 |
| Meter on failing grid | 3 | 0 | 3 |
| DJ published meters on 59 songs | 15 | 3 | 12 |
| DJ reference bar anchor hit | 3 | 0 | 3 |
| DJ reference bar anchor missed | 12 | 3 | 9 |
| Short publications on 740 clips | 200 | 0 | 200 |

S356 joint success among publications moves from 40% to 47.1%.
Coverage drops from 20/119 to 17/119. Correct joint deliveries remain
8/119. The DJ comparison measures one anchor with tolerance 10% of
one beat period. One of the three DJ withdrawals had no beat near
the anchor at all. The other two had a beat but the wrong number.
No BPM, beat count, timestamp or per-beat tempo changed on any of
the 918 original inputs. The 740 clips are below the duration gate
and test routing only.

On the [S366 model comparison](S366-BAR-AUDIT.md), two of the six
disputes where both models backed Rekordbox were withheld. One of
the two unresolved disputes was also withheld. The dispute where
both models backed a third position remained. All eight controls
survived, including the four corroborated by both models and two
where both models disagreed with both sources. These groups overlap
the S356 results. In one of the two corroborated withdrawals the
bass rival itself differed from the model consensus. Do not rotate
the bar to the strongest bass position.

## Predeclared rule

Use the [S341 control](S363-AUDIT.md) at library handoff 25d37a6.
The [host constructor](../../tools/apta_s368_bars.py) uses only
the existing delivery and source PCM. For 60–600 s stereo S16
48 kHz recordings with an existing four-beat meter, average channels.
Use the middle 70% between consecutive beats with a Hann window,
65536-point FFT and square-root magnitudes from 35 to 180 Hz.
Attribute the Euclidean distance between successive spectra divided
by the sum of their norms to the later beat. Silence scores zero.

In each time quarter require at least six changes per ordinal.
Vote for a unique nonzero ordinal with mean at least 0.05 and
at least 1.2 times the predicted first beat mean. Three or four
quarters must back the same rival to withhold. Return no meter and
phase 65535 on each beat. Preserve the remainder of the delivery.
Insufficient evidence leaves the control untouched.

Before scoring require frozen outputs. Reject any other change,
any lost S356 joint success, S366 model-supported bar, DJ anchor
hit or short output. Require at least one removal in each of the
model-contradicted disputes, S356 failed joint checks and missed
DJ anchors. No tuning on this set. A separate check against the
ten full WAV deliveries from the S341 candidate receipt found no
change. Only the synthetic S16 four-beat track was eligible there.
The 24-bit path and 3/4 detection remain unqualified.

## Reproduction

Use the S363 private WSL environment, one worker, 3 GiB VM, 90 s
per decode and 1800 s per stage. From a new private directory run
the following with absolute paths and the S360 spent labels.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -Sv 3145728
timeout 1800 python "$tools/apta_s368_bars.py" "$base" "$outputs" frozen.json
digest=adeaacfc12b16ce277748654e003606ad4ffc3aa3570febe8d85affb7e1e16c1
python "$tools/apta_s368_score.py" "$base" frozen.json "$digest" "$labels"
```

Local archive s368-20261214 holds private outputs and the bench
replay. Protocol SHA-256
`c39af9200d683180fe2294eb4f2577421764e0eb1074790fa59e919a7fa795cf`.
The [scorer](../../tools/apta_s368_score.py) checks identities,
delivery integrity and original coverage against locked sources.
Original development labels are unchanged. A second construction
of all 918 deliveries was byte-identical. All 63 targeted tests passed.

Next validate the fixed rule on separate full songs with independently
annotated bar starts. Include recordings where first-beat accents are
weak, conflicting bass patterns and verified correct controls. Track
coverage and lost correct publications. Only consider a compact Rust
implementation after transfer. This NumPy diagnostic has no P4 budget.
