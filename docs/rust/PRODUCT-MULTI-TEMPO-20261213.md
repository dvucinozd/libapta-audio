# S346 multiple tempo candidates, 2026-12-13

**Reject the selector. Preserve S341.** Three new correct grids on music
in 3/4 came with one new double-tempo publication. No existing decision
changed. The experiment did not publish new meter labels.

## Frozen development test

Starting at c888ecbd32b6ee0423699fa450b493798de0b2fa, reuse the
[S342 cohort and scoring](PRODUCT-REAL-MUSIC-GRID-AUDIT-20261213.md),
S344 lag trace and S345 forced-lag Rust probe (ruzina-apta 05927a0c,
libapta 14c2acf). Same exposed 100 GTZAN and 40 Ballroom clips,
139 complete references. No new training, independent transfer,
confidence calibration, firmware change or board test.

For each recording take the union of the original lag, three strongest
raw local peaks and strongest peaks within 3% of half and double lag.
Keep Rust's weighted correlation floor and refinement. Run at most six
lags. Consider a new grid only after complete abstention. Freeze decisions
before joining references. Reject any changed publication, new failed or
unsupported grid, or zero new passing grids on triple-meter music.

Measure positive log spectral flux on mono PCM in four bands split at
150, 500 and 2000 Hz (40 ms Hann, 10 ms hop). Use band maxima within
60 ms of beats and midpoints, normalize to pooled band means and cap
at four. Require 12 beats per half and mean beat strength at least
1.15 times midpoint strength in both halves. Compare lag-three and
lag-four cosine similarity of centered beat vectors after subtracting
positive lag-two similarity. Require the same winner in both halves,
weaker-half score at least 0.15 and separation at least 0.05. Group
rates within 1% of each group leader and require a 0.10 lead across
groups. The period is an internal cue only.

## Paired results

600 lag attempts on 140 recordings. All 73 original publications were
byte-identical. Of 67 abstentions, four became grids. One original grid
still lacks complete reference support. All 42 prior grid passes and
nine joint grid, meter and downbeat passes survived.

| Measure | S342 | S346 shadow |
|---|---:|---:|
| Published grids, all 140 | 59 | 63 |
| Passing / supported grids | 42/58 | 45/62 |
| BPM within 1% on complete references | 51 | 54 |
| Passing grids on 3/4 | 0/23 | 3/23 |
| Beat macro F1, trim5 | 0.3743 | 0.3999 |
| Downbeat macro F1, trim5 | 0.1037 | 0.1037 |

The failed addition was 1.993 times the reference tempo. The three
correct additions selected period three. Period four also recurred
at twice the intended tempo. Among the 42 already correct grids,
unrestricted selection would have returned 11 grids, six at double
tempo. The publication lock is essential.

## Where the correct pulse disappears

These counts use references after freezing. Each row counts recordings
with at least one such candidate. Groups overlap. Rate requires a
delivered BPM within 1%. Grid requires the full S342 test. The final
column ignores the lock for diagnosis. Octave groups use 3% relative
tolerance around 0.5 or 2 times reference BPM and include BPM-only rows.

| Complete group | Inputs | Initial search band covers reference | Correct rate | Passing grid available | Selected passing grid |
|---|---:|---:|---:|---:|---:|
| All | 139 | 108 | 81 | 64 | 10 |
| Triple meter | 23 | 14 | 9 | 6 | 3 |
| Full abstention | 67 | 39 | 19 | 14 | 3 |
| Half tempo | 3 | 3 | 3 | 3 | 0 |
| Double tempo | 5 | 5 | 5 | 2 | 1 |

Only one of the three half-tempo cases originally had a grid. Two
correct alternatives failed the cycle-strength check and one failed
the midpoint check. More lag proposals alone cannot fix these cases.

## Next decision

Keep S346 frozen. On separate development recordings, compare adjacent
pulse levels using whether alternate beats have distinct onset timbres
across sections. Measure slower and faster errors separately. A repeating
four-step pattern alone cannot certify the beat unit. Test triple-meter
coverage separately from downbeat placement. Require zero lost existing
passes and zero false new publications before considering a Rust port.
Do not select a period-three-only rule on these same labels.

## Reproduction and limits

Local LIBAPTA outputs/s342-apta-quality-20261213/s346 retains private
artifacts. From the parent with the WSL neural-reference Python, one
BLAS thread and 2 GiB virtual memory limit, run s346/pre.py then
timeout 900 python s346/run.py with the rust-rewrite data root argument
in a fresh output copy. Each child has 10 s. Freeze attempts and outputs.
From s346 with libapta tools and S309 helpers on PYTHONPATH run
score346.py, ceiling.py and diagnose.py with that same argument.
Construction took 141.69 s with 179684 KiB peak RSS. A separate
target/release/wav-audit replay of the ten S341 WAV controls took
56.76 s total on host. Its entire output matched candidate.txt via cmp.
All ten had existing results so the fallback never applied to them.

| Artifact | SHA-256 |
|---|---|
| Protocol | d364f0e4e16405b24c17015d0a3a18b4b2ba42b72134a9cfa1bbb180f76698fc |
| Forced Rust probe | e651ec0bb22ec5e9d3d385232266f097f6ea1a28f2524f321129577ee4391d9c |
| pulse.py | fdb8599af32871d2b2b3303e8fc43b220110fd3be97963ea6057ab3e07517770 |
| run.py | 12684e74ad2f22608cb1556fcda1e8de5bbfe1dde6abdb5586cc6fa8905d6f30 |
| Attempts | b9375f0932f93edfa2c9c1c128e1890c872268f1b219536460587358957fef5a |
| Frozen outputs | 3d261f2fbd0de882db9eb5f5251254347c0eae038803f03875a8aa48615a1d15 |
| Ten WAV replay | ce1146274244c2e4566c8af0d702db4e9cb54115ab930e1851b5539156915e78 |
