# S390 whole-track octave veto

Registered against 7ace65c before candidate implementation. Host only,
no training. S341 immutable. Compare with the rejected S387 diagnostic
on all 32 S387 development tracks and 26 additional electronic tracks.
Use the S387 package and nominal bindings on development. New official
osu! catalogue snapshot uses S387 genres, 60–600 s, unique artist IDs,
excluding S386 and S387 artists by ID and prior names in package URLs.
First page per rate, URL SHA order, up to five round-robin passes over
90,82,91,83,92,84,93,81,94 BPM with unique exact doubles, cap 16 pairs.
13 pairs available, 26 distinct primary artist names. No replacements.
Ignore two optional JPEG covers. Reject exact PCM overlap as in S387
including the S387 set on transfer. Collaboration and alternate encodings
remain unresolved. Diagnostic transfer only. Keep all private data local.

| Transfer binding | SHA-256 |
|---|---|
| URLs | 344dd32931265b6d88c05b55035fec7fc4d7c9796d71cc401d2c77c7b327695b |
| Packages | 5a84af9d62258622276d5f2596a4e97c424fa69e54626a40f0877c678c120e91 |
| Nominal | e79d63ea7b40aec309e8fc777ca57d52fa9f1353c332f4525c18eac8794795ce |

Hypothesis — repeated changes in spectral balance together with rhythmic
accents can veto an octave mistake despite unanimous local S387 votes.
Use only S375 PCM bands. Center each log spectrum across bands to remove
broadband level. Take absolute frame differences for spectral movement
and mean positive uncentered band differences for rhythmic accents.
For each stream use S387 evidence over the entire song. Retain the
S387 rate only if both slow clocks agree within 1% of its folded rate
and both contrasts support its level by at least 0.01. Otherwise abstain.
Report each single veto as an ablation only. Bypass every S341 delivery.

Freeze both captures before opening timing labels. Use S386 grade at 1%
and S387 matched pairs. Require on each set at least eight matched pairs,
two correct additions per level, zero incorrect or unknown additions
including exclusions, identical S341 deliveries and no lost correct S387
additions. Report all exclusions. Reject on any musical failure without
retuning. Invalid integrity or incomplete run permits repair and replay
only. One worker, 3 GiB VM, 90 s child and 1800 s stage limits.

## Result — reject on both sets

| Matched set | Pairs | S341 kept | Missing before | Correct additions | Half | Double | Still missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development S387 | 14 | 7 | 21 | 13 | 1 | 1 | 6 |
| Separate artists S387 rule | 11 | 5 | 17 | 5 | 4 | 0 | 8 |
| Separate artists S390 joint | 11 | 5 | 17 | 5 | 3 | 0 | 9 |

Development counts were identical for all variants. On separate artists
the spectral check alone gave the joint result. Its contrast opposed
one incorrect half-rate proposal. The rhythm check alone retained every
proposal. Both cues supported the other three half rates and both
development mistakes. They share the original period search and contrast,
so agreement provides little independent evidence. The joint rule
withheld one error and corrected no rates. No correct additions were lost.

Two variable charts per set excluded two pairs per set. All eight
excluded tracks lacked S341 deliveries. Each set added one correct
estimate on a stable partner. Transfer also added one ungradable estimate
on a variable chart, a separate veto. The remaining five were silent.
The 12 preserved S341 results include two development errors and one
transfer double rate. No native code changed. No P4 or release claim.

## Reproduction

Frozen 6cdb45e stopped after development capture before grading because
quarter tuples compared unequal to JSON lists. The failed run took
93.12 s (285728 KiB). At eaad1c7b95559c54dafe279e5b01b0ffd33a1790
normalize the representation and test round-trip equality. No thresholds
changed. All 32 original capture records replayed exactly for prior fields.
All 58 control/probe byte comparisons passed. Exact PCM, primary names
and IDs were disjoint across sets. Both cohorts were frozen together
before chart scoring. Repeat scoring was byte-identical. 151 tests passed.
Capture 144.37 s (339312 KiB peak RSS), scoring 1.53 s (58216 KiB).

Use the [S387](S387-OCTAVES.md) environment and private S390 directory
with numbered packages, bindings and nominal manifest. Use fresh output names.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s390_capture.py" "$base" capture.json > retry.log
timeout 1800 python "$tools/apta_s390_score.py" capture.json "$(tail -1 retry.log)" "$base/s387-20261214" scores.json
```

| Artifact | SHA-256 |
|---|---|
| Protocol at eaad1c7 | 0db36f7be2e36b03e748f2f582b0534b5ee5bd6ee2917834dccb0dd9fc25192f |
| Capture | 33dd298ef615e56adb5d1ba962a6a1267a33e0279799ba92fc3a905259485d05 |
| Scores | d7df17089d2224325976b1c61e82f7a65980cab365e0d041d1acb81a524cd319 |
