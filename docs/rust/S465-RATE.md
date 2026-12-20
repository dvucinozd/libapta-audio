# S465 · Sample-rate sensitivity at the phase decision

[Protocol](S465-PLAN.md) · [Host replay](../../tools/apta_s465.py)

**Interaction. Keep S341 unchanged.** All four S365 recordings were
previously exposed. Three retained grids across both direct rates and
both conversions. On those controls, beat counts did not change and the
largest tempo difference was 0.008 BPM. This does not imply identical
beat positions. All 16 instrumented tempo/count pairs matched the frozen
uninstrumented replay. Each conversion reproduced the direct output at
its destination rate at millibpm and beat-count resolution.

## Why S365 04 diverges

Both direct inputs select correlation lag 54, fundamental peak 1689 and
102885 millibpm. The refined periods are 54.672804284 and 54.672769619
analysis hops respectively. The difference accumulates to only about
0.16 ms over 422 periods. The shared peak is selected on a discrete
55-cell circle, with adjacent positions approximately 10.6 ms apart.

| Input features | Period from | First shared cell | Last quarter support | Fundamental phase |
| --- | --- | ---: | ---: | --- |
| 44.1 kHz | 44.1 kHz | 29 | 0 | absent |
| 44.1 kHz | 48 kHz | 30 | 1.502 | accepted |
| 48 kHz | 44.1 kHz | 30 | 1.506 | accepted |
| 48 kHz | 48 kHz | 30 | 1.505 | accepted |

Support zero means no qualifying local peak within 50 ms of that cell.
At 44.1 kHz the second candidate also fails the final quarter. The
harmonic retry succeeds at 102842 millibpm but only the fundamental
can supply a grid. At 48 kHz the original phase passes and yields 422
beats at 102885 millibpm. Both diagnostic substitutions admit a phase.
Only one changes the decision. Neither a period-only nor a feature-only
explanation accounts for both directions. No labels were used. Accepting
a phase in this diagnostic says nothing about its musical correctness.

## Next

S466 should test continuous peak localization with the existing 50 ms
limit, first on synthetic boundary cases, then on paired rates and
frozen correct, wrong and abstaining controls. Require no lost correct
grids or new wrong grids. Do not widen the tolerance or resample all
MP3s based on this example. Keep the owner integration and board budget
separate. No change to firmware, model, native meter policy or thresholds.

## Reproduction

Run from clean f176fa85d03266c37e8799bdd6dbb1526e581c9b with Rust 1.95,
offline dependencies and FFmpeg 6.1.1 in Ubuntu. A preflight escaped-line
break in the generated trace was fixed before freeze. Synthetic 120 BPM
passed at both rates and both conversions. The two real runs were
byte-identical. Private output SHA-256
`8aa7e6c050ce2543a3d9585c312e17468f85292f3f12ad81e51b4af82f1560e6`.

```sh
export CARGO_BUILD_JOBS=1
ulimit -v 3145728
timeout 1800 python3 tools/apta_s465.py
for i in 1 2; do
  timeout 1800 python3 tools/apta_s465.py "$private/s365-clock/import" > "$private/run$i"
done
cmp "$private/run1" "$private/run2"
```
