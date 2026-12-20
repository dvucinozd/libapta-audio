# S451 · Triple-meter grid loss, 2026-12-20

[Plan](S451-PLAN.md) · [Aggregate results](S451-RESULTS.json) ·
[S450](S450-METER.md)

**Keep S341 and beat-only delivery.** The first loss on triple-meter clips
is usually the tempo search. A distinct short-duration limit prevents
the final BPM fallback from recovering many abstentions. Neither explains
every full-length failure. Do not change bar numbering from these results.

## First applicable failure

Counts are mutually exclusive. Wrong tempo takes precedence over any grid
or meter present. A missing BPM has no published tempo to grade.

| Stage | 3/4 clips | 4/4 clips | 3/4 drums | 4/4 drums |
| --- | ---: | ---: | ---: | ---: |
| Supported meter inventory | 50 | 665 | 4 | 11 |
| No BPM | 44 | 261 | 1 | 0 |
| Wrong rate | 3 | 95 | 1 | 3 |
| Matching BPM only | 2 | 37 | 1 | 2 |
| Grid with incomplete reference | 0 | 1 | 0 | 0 |
| Failed grid at matching rate | 0 | 20 | 0 | 2 |
| Passing grid without meter | 0 | 109 | 0 | 1 |
| Wrong numerator on passing grid | 0 | 2 | 0 | 0 |
| Wrong bar on matching meter and passing grid | 0 | 94 | 1 | 2 |
| Joint pass | 1 | 46 | 0 | 1 |

All 756 replays matched archived raw output and the control binary byte
for byte. The 25 unknown-meter clips and one unsupported drum alignment
stay outside the table. [S446](S446-AUDIT.md) and S450B aggregates reproduced
with pinned digests. The same 29 aligned S446 meter outputs include 11
joint passes and 18 ordinal disputes. No new estimator or promotion.

## Diagnosis

* **First search.** The reference lay outside the continuous ±2.5% window
  around the prior-weighted lag winner on 46/50 triple and 309/665 quadruple
  clips. This is a geometric warning, not a discrete frequency veto.
  Five triple clips reached a first refined rate within 1%. Two were
  double, none half, eight near other listed multiples and 35 outside
  all listed ratios. Among the six actual BPM outputs three matched, two
  were double and one was at 2/3. No blanket octave correction follows.
* **Phase.** Of the five matching initial estimates, one yielded a grid.
  On the other four both phase candidates hit the absolute 1.2 floor in at
  least one quarter (eight first failed checks). The two correct BPM-only
  outputs came via the harmonic retry. The retry checks support at the
  implied period and cannot publish a grid. Of the four emitted triple
  grids, three already had the wrong tempo. Only one was eligible for a
  downstream meter decision at the correct rate, and it passed.
* **Fallback.** All 44 missing triple and 261 missing quadruple tempos
  terminated at start_quarter. Its ±1% frequency range must contain
  at least three integer bins. A roughly 7.5 s quarter at 120 BPM has
  a centre near bin 60 and spans about 1.2 bins, insufficient for an
  interior peak. This is the last rejection after both phase attempts
  failed. It does not show that a wider search would be correct.
* **Controls.** Even on the 26 complete steady triple clips, 23 missed
  the continuous first window, 22 lacked BPM and one passed jointly.
  The corresponding quadruple counts were 226, 172 and 44 out of 541.
  The post-score source split found misses on 20/20 Ballroom and 26/30
  GTZAN triple clips. The 4/4 comparison was 3/20 and 306/645. These
  exposed collections differ in genre and recording conditions.
* **Lag ranking.** Of the 46 outside-window triple cases, 42 had a
  lag within 1% at or above 0.14. Only three ranked second and two
  fourth. Four cases had no integer lag in tolerance. These ranks use
  reference information and count all individual lag bins, including
  adjacent bins. They are not a deployable shortlist or independent peaks.
* **Longer controls.** Four S450B triple drum performances reached four
  different routes: ambiguous original phase, ambiguous harmonic retry,
  quarter edge rejection and a grid with correct numerator but wrong bar.
  Two first-window misses, two correct final tempos, one other rate and
  one abstention. The grid loss is not explained by clip length alone.
  Two drummers and a metronome proxy cannot establish general reliability.

## Reproduction

Baseline ab700a73, registration 8588ed5. The initial S405 build stopped
before measurement because the current consumer added an overview API.
The retry stages only the archived S430 consumer file from ruzina-apta
05927a0c in the private probe. Its hash is checked. No checkout switch.
The S341 Rust source, thresholds and reference labels are unchanged.
Inputs and raw traces remain outside Git. Keep S450 inputs and offline
Cargo cache in the existing WSL environment.

~~~bash
set -eu
umask 077
export PATH="$HOME/.cargo/bin:$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
base="$HOME/.local/share/libapta-audio/rust-rewrite"
source "$base/neural-reference-20261022/venv/bin/activate"
tools="$PWD/tools"
export PYTHONPATH="$tools"
labels="$HOME/apta-dev/dj-final/frozen-labels.csv"
cd "$(mktemp -d)"
ulimit -v 3145728
timeout 1800 python "$tools/apta_s451_capture.py" "$base"
ln -s "$base/s446-20261219/capture.json" .
for n in report repeat; do
    timeout 1800 python "$tools/apta_s451_score.py" "$base" "$labels" \
      53e464809c01723fc37cbc6bfe58da8c177550c1ff3aef8de9c90549b1f679da "$n.json"
done
cmp report.json repeat.json
cmp report.json "$tools/../docs/rust/S451-RESULTS.json"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
~~~

One worker, 226.22 s capture including build, peak 295840 KiB RSS.
Initial paired scores identical. Adding the source split reproduced all
initial fields. Final scores identical in 8.50 and 8.01 s, peak 88744 KiB.
300 Python tests passed. Host development only, no hardware or holdout.

| Artifact | SHA-256 |
| --- | --- |
| Frozen trace | 53e464809c01723fc37cbc6bfe58da8c177550c1ff3aef8de9c90549b1f679da |
| Initial report | 69d3ffd60ce05aa3d18b083b3022e0eaf74fdeaa9870cff4c543aa5988ea85b4 |
| With source split | 8fcb5bdf24e9d0566380fa3d5445ec22f38cc2e63a84e871e3cac596a2281f7a |

## Next step S452

Bound one host diagnostic to distinguish the effect of the existing
125 BPM prior from the underlying correlation. Compare raw and weighted
lag winners on identical PCM before reference scoring. Use matched
4/4 controls and whole songs, retain all existing results. If raw
correlation does not recover reference windows without losing controls,
close that route. Do not widen the quarter gate, revisit the S428 octave
rule or modify meter publication in this step.
