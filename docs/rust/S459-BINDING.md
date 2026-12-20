# S459 · Whole-song binding incomplete

[Plan](S459-PLAN.md) · [Aggregate preflight](S459-RESULTS.json) ·
[S458 inventory](S458-INVENTORY.md)

**S341 scoring NOT RUN.** No identified local copy of either shortlisted
Harmonix triple recording. Neither has a matched local control. Keep
the musical question open. No BPM, grid, meter, device or release result.

## Search and evidence

Screened 2046 local audio filenames in available music, downloads,
desktop, documents and backup folders. Mutagen returned duration for
2045 files. Only 563 supplied both artist and title fields. One unread
MP3 had no matching filename. This cannot exclude untagged copies or
other libraries. No reserved evaluation or external audio was requested
by the script. Private paths, labels and recordings stay outside Git.

Reproduced S458 support for two triple and 666 quadruple annotations.
Two distinct local 4/4 PCM candidates matched by name and duration.
Both fall outside the tempo match gate for both targets. Both also had
ambiguous timing in at least one third under the independent alignment
preflight. The screen stops at the first unreliable third. It cannot
determine master identity, drift or the cause of the duration difference.
Do not score these candidates or reuse an arbitrary offset.

A private acquisition CSV pairs each target with an available **label**
for a different artist in 4/4, using the same metadata BPM and duration
within 20%. These are edition suggestions only. The CSV and input drop
folder are under the local outputs/s459-20261220 directory.

## Resume S459

Obtain authorized copies or their local paths. Inspect the edition
identifiers in editions.csv, refresh the private inventory and bind PCM.
Check for previous exposure, equal PCM, alternate masters, offsets in
all thirds, and duplicate artists. Resolve uncertain alignment independently
before admitting any reference. Freeze a label-blind S341 replay before
grading. Keep published timing, raw numerator and bar alignment separate.
If these editions are unavailable, use independently annotated permitted
full arrangements. Avoid further shortlist tuning on the short clips.

## Reproduction

Source 4d28c59afc8572372a206961b70b74bb365d4ae6. S458 WSL environment,
Python 3.12.3, FFmpeg and frozen S458 archive. The private JSON array
contains Windows path, artist, title and duration in seconds per file.
Use the same local files. Audio identity remains unverified.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in a b; do
  timeout 1800 python "$tools/apta_s459_binding.py" "$archive" "$media" > "$i.json"
done
cmp a.json b.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Two runs took 25.19 and 19.92 s, maximum 216620 KiB RSS. Identical
aggregate SHA-256 `fb9c1a7f33bb116caad16cd7a162ff852bbe548d8675e83f5eeef0278c030528`.
All 324 tests passed, including synthetic constant offset, changed
offset, silence and periodic ambiguity.
