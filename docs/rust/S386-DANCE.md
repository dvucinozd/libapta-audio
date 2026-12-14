# S386 recorded electronic music transfer

Parent efefc57. **Reject S381 for integration.** The frozen rule added
two matching rates, one half-rate error and one publication without a
constant reference. All 12 previous outputs were unchanged. Keep S341.

## Independent comparison

Use complete MP3s from the [official osu! Featured Artists catalogue](https://osu.ppy.sh/beatmaps/artists/).
The accompanying [timing points](https://osu.ppy.sh/wiki/en/Client/File_formats/osu_%28file_format%29)
give an external beat convention. They do not establish listener preference,
manually verified individual beats, or Rekordbox equivalence. No known prior
project use of this collection. The nine artists were chosen for electronic
music coverage. Take up to five distinct package URLs per artist ordered
by SHA-256 of the original URL. One escaped query delimiter was corrected
before measurement. Pin all 44 packages and retain the manifest, audio and
individual results privately. No exact decoded duplicates within this set
or against S350, S356, DJ controls, S381, S382 and S385. Alternate encodings
and unrelated model training overlap remain unverified.

All 44 supplied tracks were eligible (174.6 to 353.7 seconds). Use S385
FFmpeg settings, S382 detect with byte-for-byte S341 parity, S380 envelopes
and the S381 Rust decision. Save predictions before parsing charts.
Require exact audio filename, explicit independent timing points, ignoring
inherited velocity changes, 40 to 300 BPM, first point by 20% of duration,
at least 16 beats and max/min rate ratio at most 1.001. Use the first
explicit rate as reference with 1% tolerance, including half and double.
Gate requires a correct addition, zero wrong or unknown additions and no
changed prior outputs. No retuning.

| Population | Correct | Half | Double | Other error | Unknown published | Absent |
|---|---:|---:|---:|---:|---:|---:|
| S341 all 44 | 11 | 0 | 0 | 1 | 0 | 32 |
| Plain median on 32 missing | 9 | 14 | 1 | 4 | 4 | 0 |
| S381 on 32 missing | 2 | 1 | 0 | 0 | 1 | 28 |
| Combined all 44 | 13 | 1 | 0 | 1 | 1 | 28 |

40 stable clocks and four variable maps. One variable map received a
proposal. Rejections were first-peak support (19), path support (5) and
octave ambiguity (4). Both matching proposals also matched by median.

## Grids and post-score investigation

For single-point maps extend the unshifted beat lattice in both directions
within the file. Require one-to-one F1 within 70 ms at least 0.80 overall
and 0.70 in each quarter. Ten of 12 existing grids passed. All five
published numerators agreed. No downbeat or meter denominator claim.

One failure had about two thirds of the reference rate and beat count.
The other had the correct count in each quarter and overall F1 of 0.856,
but first-quarter F1 of 0.425. Median absolute distance to the nearest
reference beat decreased from 72 to 55 to 39 to 23 ms. Do not shift the
reference to improve the score. MP3 time origin remains a possible factor.

Among the 28 stable abstentions, 25 were at least 160 BPM. All 14
half-rate medians occurred in that group. Only three slower controls
prevent a meaningful claim about frequency by tempo band. The 160 BPM
split is exploratory and unavailable to the detector. Next compare paired
slow and fast hypotheses on an artist-disjoint set balanced across actual
slow rates and their doubles. Preserve an explicit variable-rate group
and unchanged publications. Do not double rates unconditionally.

## Reproduction

Use the S385 private environment, retained numbered archives and bindings
(one SHA-256 per line in acquisition order). One worker, 3 GiB VM, 90 s
per child and 1800 s per stage.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s386_capture.py" "$base" . capture.json > log
timeout 1800 python "$tools/apta_s386_score.py" . capture.json "$(tail -1 log)" scores.json
python "$tools/apta_s386_audit.py" . capture.json scores.json
```

137 tests passed. A synthetic test originally expected a quarter missing
10 of 30 beats to fail. Its F1 is 0.80. Test both that pass and a loss
of 15 beats without changing thresholds. Repeated grading was byte-identical.
Capture 119.56 s (123612 KiB peak RSS), grading 1.90 s (53536 KiB).
Host only. No firmware, hardware, formal holdouts or release changes.

| Private artifact | SHA-256 |
|---|---|
| Protocol | 833aed073251e3022b0320e5a7ff71ce175cf430e88ef46e2b6a5f2e175feb9b |
| Packages manifest | e48541130579e714154952b0f83dcd1b8b5120ace4b095d2ea212328590066e7 |
| Capture | 7fcf0dba8b749d3b2f474beff3387c24df182d7730432eafa0ee0ea379977c62 |
| Scores | 1343ffd98f1392b4b3f38ac01ebb7718a5b31d58241c37e3c7b5c452062464bd |
