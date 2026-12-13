# S342-S345 real music grid and meter audit, 2026-12-13

**Development result. Keep the S341 decisions. Reject both shadow changes.**
The strongest beat in a bar is often a poor downbeat witness. The other
major failure starts earlier, when only one pulse rate survives.

## Inputs and boundaries

The host called the S341 full WAV analysis and delivery code from
ruzina-apta 05927a0c with libapta 14c2acf137a8c709ce04889b00d5b105d0230afa.
Input was PCM only. No embedded scheduling, UI or board qualification.
Synthetic 30 s 120 BPM controls returned 60 beats and the expected 3/4
and 4/4. The comparison used 100 exposed GTZAN requests (ten per genre)
and all 40 Ballroom development recordings (20 per meter), checked
against their prepared hashes. All 140 decoded PCM hashes were distinct.
Use the GTZAN requested prefix (at most 30 s) and full Ballroom input,
48 kHz stereo S16. These are short excerpts. No reserved split, MIDI
render, Rekordbox timing or fresh acceptance claim. Source independence
beyond exact audio identity is unverified.

## S342 results

Use the S309 full-span diagnostic. A reference needs at least 16 beats,
coverage of at least 80% of the audio and beats in all quarters. Match
one-to-one within 70 ms. Require tempo within 1% of the median-interval
reference, whole F1 at least 0.80 and every quarter at least 0.70.
One published Ballroom grid lacks complete reference support. Retain
that recording in the all-source denominator.

| Corpus | All | Complete | BPM emitted | Grids emitted | Grids on complete references | Grid passes | Meter emitted | Exact meter | Joint passes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GTZAN | 100 | 100 | 54 | 41 | 41 | 33 | 25 | 22 | 5 |
| Ballroom | 40 | 39 | 19 | 18 | 17 | 9 | 12 | 11 | 4 |
| Combined | 140 | 139 | 73 | 59 | 58 | 42 | 37 | 33 | 9 |

The 42 passes represent 72.4% of supported publications and 30% of
all inputs. Another 14 inputs received tempo alone and 67 received no
final result. Of the 16 failed grids, six had half/double tempo within
1%, eight other tempo misses and two timing failures at correct tempo.
Four tempo misses still had whole F1 above 0.95. Median interval tempo
can penalize small differences on quantized or expressive annotations.

Reference steadiness was defined as at least 80% of intervals within
3% of the median. On complete references the grid passed on 40/101
steady and 2/38 less steady recordings. This is a label-side diagnostic.

There were 112 reference 4/4, 23 reference 3/4 and five unknown
numerators. Of 37 meter publications, 33 had the exact fraction.
No unknown reference received a meter. The first published downbeat
matched a reference downbeat within 10% of the local beat on 9/32
supported publications. Five more were outside reference support.
A joint pass requires a passing grid, exact fraction and trimmed
downbeat F1 at least 0.80. Only nine passed, all in 4/4. Among the
23 triple-meter tracks there were three grids, one exact fraction and
zero passing grids.

Canonical event_metrics with mir_eval 0.8.2, 5 s trim, 70 ms tolerance,
macro over all 140 including empty estimates as zero, gave beat F1
0.3743, beat CMLt 0.3352, downbeat F1 0.1037 and downbeat CMLt 0.0763.
On publications only, beat F1 was 0.8882 and downbeat F1 was 0.3925.
Canonical score_points on delivered millisecond beats converted back
to frames in [5,25) s used actual successors including context beyond
the window. All 140 reference windows were complete. Of 2,417 points,
all scored, 2,123 passed phase, 1,662 passed period and none lacked
a successor. Window counts were 43 phase, 24 period, 21 joint,
41 one-to-one phase and 20 complete sequences. This stricter measure
is separate from the S309 diagnostic.

## S343 bar phase

On 24 passing grids with correct fraction, rotating the existing beats
using reference labels solely as an oracle reached downbeat F1 >=0.80
on all 24. Nine needed no shift, four needed +1, three +2 and eight +3.
A constant offset correction cannot solve this.

The label-blind shadow filter required the proposed downbeat to lead
all other phases by over 10% in both halves on positive bass RMS changes
(150 Hz low-pass, 10-80 ms each side, three samples per phase minimum).
Synthetic shifted, silent and half-missing controls rejected as intended.
Only 13 meters remained, ten correct. Wrong supported first downbeats
fell from 23 to six, but correct supported witnesses also fell from
nine to five. Joint passes fell to four and downbeat macro F1 to
0.0564. Reject on lost correct decisions. No threshold adjustment.

## S344-S345 tempo diagnosis

Two instrumented replays reproduced every S342 delivery exactly.
All 67 full abstentions exhausted primary and harmonic phase support
and reached start_quarter with fewer than three frequency bins in
the +/-1% band. That fallback cannot refine an interior peak on these
short inputs. This says nothing about its long-track effectiveness.
On 3/4 the primary refined tempo was within 1% on only 1/23.

Number of complete references within the +/-2.5% search band of a
local correlation peak. These are upper bounds for a label-aware
choice of coarse search band, not achieved tempos.

| Reference | Weighted top 1 / 3 / 5 | Raw top 1 / 3 / 5 |
|---|---:|---:|
| 3/4 (23) | 1 / 2 / 4 | 1 / 14 / 15 |
| 4/4 (111) | 65 / 76 / 81 | 39 / 85 / 95 |
| All (139) | 67 / 80 / 87 | 41 / 101 / 113 |

Removing the 125 BPM prior outright would lose first-choice coverage.
S345 tried one extra raw top-three peak near 1.5 or 2/3 of the winning
lag (3% tolerance, existing weighted floor 0.14), only on abstentions.
All 73 prior outputs were preserved. Of 21 retries, nine emitted BPM,
two within tolerance. Only one of six new grids passed and none passed
in 3/4. Beat macro F1 rose to 0.4033, but the false publications veto
the change. No new meter was allowed.

## Next experiment

Separate pulse-rate selection from bar rotation. For tempo, retain the
current winner alongside ranked raw peaks and test whether a three-beat
accent cycle distinguishes triple meter from subdivisions before changing
any publication. For bar phase, first test an independent phrase-boundary
cue on the 24 fixed grids, keeping time and meter immutable. Require
preservation of the nine joint successes, report every lost witness,
then test on separate development material before any target change.
Do not infer production accuracy or P4 timing from this audit.

## Local evidence

Under LIBAPTA outputs/s342-apta-quality-20261213, run the archived
construct.py with the rust-rewrite data root, then score342.py with
the S309 compare and score helpers plus libapta tools on PYTHONPATH.
The private directory retains the protocols, Cargo lock, host reader,
mask.py, joined.py, trace and ranks replays, rank.py and family.py.
Use fresh directories for replays. Audio and per-source results stay local.

| Artifact | SHA-256 |
|---|---|
| S342 protocol | ec828ad8bc1a7251ae304a78ac83e212c70cd423042a04ded74af0b0cba12173 |
| Frozen outputs | 8fe7f7cbfcdc18b74b2ae0ae226dd444c213b2976cbd05a6a0ea6aebecdebe15 |
| S343 mask | 8fcd0b7a162b280c951c5230cddd572e9bca6b1ecc86ce966b7554b271af79ba |
| S344 lag trace | 5afd45ee417545c2494d9f5dcc4b2ae0682aecd9d270f3ef1d087bd386c2f2ae |
| S345 outputs | f6b8763ae6213e9c4b7ce295b3ef8f53b875f753b4049d1320e428e1ef6d97d7 |
