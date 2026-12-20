# S458 · Whole-song inventory and chart replay

[Plan](S458-PLAN.md) · [Results](S458-RESULTS.json)

**No verified whole-song 3/4 audio and event-label pair in the screened
development material.** Keep S341 and native beat-only delivery. No new
ranking rule or qualification. The gap is access to the matching recording
and a verified timeline. This inventory does not rule out other sources.

## Local development evidence

* [S446](S446-AUDIT.md) has 178 whole-song four-beat references.
  All 35 archived [S373](S373-TRANSFER.md) live annotation files cycle
  through four positions, including one over the duration limit.
* [S450](S450-METER.md) has 14 complete triple-meter voice/piano
  performances with bar starts but no taps for interior beats. Keep
  rendered drummer controls separate. [S385](S385-MUSICNET.md) offers
  score-derived timing. The 740 S350 inputs are clips.
* S386, S387, S390, S402 and S408 contain 285 exposed osu! packages.
  Count explicit [timing points](https://raw.githubusercontent.com/ppy/osu-wiki/master/wiki/Client/File_formats/osu_%28file_format%29/en.md)
  only. 263 constant four-beat, two constant three-beat, 20 other or mixed.
  The field gives beats per bar. It cannot alone establish a 3/4 score.
  There are 255 case-folded artist tags. All 283 archived decoded hashes
  are unique and disjoint from S446. Two packages lack a decoded binding.
  Aliases, alternate masters and training overlap remain unresolved.

## S341 proxy replay

The single-anchor screen yielded two triple and 212 four-beat options.
Both triples are complete packaged tracks lasting about 195 and 256 s.
Each was matched to one 4/4 proxy from its cohort within 5% tempo.
All four artist tags and decoded hashes differ. Every PCM matched the
archive. All three available earlier raw outputs matched byte for byte.

| Chart proxy | Count | Tempo within 1% | Half/double | Other rate | Missing BPM | Grid emitted | Raw meter |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Three beats | 2 | 0 | 0 | 2 | 0 | 1 | 0 |
| Four beats | 2 | 0 | 0 | 0 | 2 | 0 | 0 |

These are chart disagreements on previously exposed tracks. Each chart
has only one timing anchor. Grid alignment, downbeat accuracy, and the
musical correctness of the chart rate remain ungraded.

## Public annotation search and S459

The [Harmonix Set](https://github.com/urinieto/harmonixset/tree/64abeb509429e73d74559fb98e621dac866efea1)
provides human annotations. The separate metadata-only screen covered
912 entries without retrieving recordings or spectrograms. Four were
tagged 3/4 and 890 tagged 4/4. Among tracks of 60–600 s, require at least
16 increasing beats, cyclic positions, bars incrementing on beat one
and first/last events in the first/last 10% of reported duration.
Two triple entries from two artists and 666 quadruple entries from 401
artist tags passed. Rejections may reflect meter changes or annotation
conventions. [KRAISLER](https://zenodo.org/records/21082251) describes
excerpts, so it was excluded before audio acquisition.

S459 should locate authorized copies of the two shortlisted editions
using the private artist, title, release and identifier list. Match
one distinct artist 4/4 control per recording from the same collection
by available duration and tempo. Verify master identity, start offset,
drift at beginning/middle/end, duplicate PCM and prior exposure before
scoring. Freeze a label-independent S341 run and report BPM, event
alignment, meter and downbeats separately. If matching audio is unavailable,
request locally owned recordings or arrange independent beat and bar
annotation on complete permitted tracks. Keep uncertain matches ungraded.
Two triple recordings would support a pilot only. No reserved data opened.

## Reproduction

Capture code 99c16549e4c795a3f83525cc8605789d6c2f84af. S457 private WSL
environment with Python 3.12.3, FFmpeg 6.1.1 and the frozen S341 control.
Use an empty private folder. The optional public metadata supplement
requires the [pinned repository archive](https://codeload.github.com/urinieto/harmonixset/zip/64abeb509429e73d74559fb98e621dac866efea1)
as labels.zip. Scripts check source hashes. CSV stays private.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in score repeat; do
  timeout 1800 python "$tools/apta_s458_inventory.py" "$base" "$i.json"
  python "$tools/apta_s458_labels.py" labels.zip "$i.csv" > "$i-labels.json"
done
cmp score.json repeat.json
cmp score.csv repeat.csv
cmp score-labels.json repeat-labels.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Local replay 17.35 and 14.17 s, peak 104564 KiB. Identical reports
SHA-256 `e0b8c96c18be870aef06b2bc8e6b157f76395db92baa573981ad70114c1c1f07`.
322 tests passed. Supplement CSV and counts reproduced twice. No device,
independent transfer, training or release claim.
