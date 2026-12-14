# S385 frozen S381 transfer on recorded classical music

Parent 83acc5a. No qualifying gain. Preserve S341 and do not port S381.
No training, reserved evaluation sets, firmware or release changes.

## Source and scope

[MusicNet](https://zenodo.org/records/5120004) by Thickstun, Harchaoui
and Kakade provides recordings with score events aligned by dynamic
time warping and checked by musicians. These are independent of our
detector. They provide score quarter-note proxies, not tapped beats or
DJ grids. Use the [pinned mirror](https://huggingface.co/datasets/DreamyWanderer/MusicNet/tree/15078b3037afe83bdcacb9cea14232e4debffd2b/data/train).
No known previous project use. Select all 30 train WAVs of 6100000 to
24000000 bytes inclusive by metadata before measuring. This favors short
performances. Analyze complete supplied files without claiming complete
multi-movement works. No identical decoded PCM within the set or against
S350, S356, prior DJ controls, S381 or S382. This cannot exclude alternate
encodings, performances or overlap with unrelated model training.

All sources were mono 44100 Hz float WAV. Decode to 48 kHz stereo PCM16
with FFmpeg. One fell outside 60 to 600 seconds. The 29 retained files
lasted 60.003 to 134.269 seconds. Use S382 detect with byte-for-byte S341
control comparison and identical frozen S380 and S381 executables. Save
decisions before fetching CSVs. Verify WAV LFS SHA-256 and CSV Git blob IDs.

## Registered comparison

Use note onsets with start_beat within 1e-6 of an integer. Group chords
by that index using the median start_time in 44100 Hz samples. Require
16 distinct increasing anchors spanning 80% of the recording. Regress
time against actual beat indices, preserving gaps. Within 12 s windows
every 3 s require six anchors spanning 8 s. Require 70% window coverage
and all four quarters represented. Global error must be within 1% and
local error within 2% in 80% of covered windows and 70% per quarter.
Report half and double within 1% of those global levels. Compare plain
path median. Require at least one correct addition, no wrong or unknown
addition and no change to any previously delivered result.

## Results

19 usable references. Six failed span, three failed window coverage and
one had too few anchors. All five existing outputs were unchanged.
Among them one was double, one had another error and three lacked
reference support. On 24 abstentions S381 rejected 23 for path support
and one for first-rank support. No additions. The median had six double,
one half, nine other global errors, one local failure and seven unknowns.

An exploratory reference-only search after grading tested feasibility
of any fixed BPM in 40 to 300 at 0.01 resolution inside the global
tolerance. Only 5 of 19 could pass. Among 17 supported abstentions,
four were feasible and all four failed path support. The remaining 13
could not pass with any single rate under this scoring rule. This is
a property of these references and thresholds. It does not prove a
specific cause of tempo variation. Do not feed this search into detection.

Keep this set for variable-tempo stress testing. Next seek recorded
dance music with independent stable beat maps to evaluate the product
case. Do not tune on the four exposed cases.

## Reproduction

Use the S382 environment with tools, base and outputs as before. Store
the pinned mirror API tree response for data/train?limit=1000 as tree.
Fetch selected files by basename into a private directory, WAVs first.
Generate seen with S369 prior using the checked control assets.

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
python - "$base" "$outputs" <<'PY'
from pathlib import Path
import sys
from apta_s369_transfer import prior
Path('seen').write_text('\n'.join(sorted(prior(*map(Path, sys.argv[1:])))))
PY
timeout 1800 python "$tools/apta_s385_capture.py" "$base" . capture.json > digest
# Fetch the matching CSV files only after capture.
timeout 1800 python "$tools/apta_s385_score.py" . capture.json "$(cat digest)" scores.json
python "$tools/apta_s385_ceiling.py" . capture.json scores.json
```

133 tests passed. Repeated capture and grading were byte-identical.
Single worker, 3 GiB VM, 90 s child and 1800 s stage limits. Capture
25.71 s (123520 KiB peak RSS), grading 1.42 s (43204 KiB), excluding
downloads and prior inventory. No hardware evidence.

| Private artifact | SHA-256 |
|---|---|
| Protocol | a29c9ad35d3b4c173217e3cf124cf2fa32ea3d1be324e5fd40018b8c7459395b |
| Capture | 4c1389878c82e9f06ea8e9edd0390c571549d8c41dbe17c76245cfae4b4b7f02 |
| Scores | f6956d2dec18ef7f98419761f7a47b62950eaa8578f4a8bab127668d74bd715a |
