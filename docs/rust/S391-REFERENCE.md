# S391 half-rate reference audit

Parent 6b7afd3. Replay the frozen S390 transfer grades. Select all four
matched half-rate S387 additions on S341 abstentions, including the one
withheld by S390. Use the S389 PCM, DAT/EXT and quarter alignment checks
and the same automatic Rekordbox analysis in one batch. Keep settings
unchanged. Record observed limits because chart clocks may exceed the
analysis range. Compare supported rates within 1% of the chart and the
proposal separately. Retain neither and unknown categories. No relabeling,
tuning, hardware, formal holdout or publication changes. Integrity failures
invalidate the comparison pending repair. One worker, 3 GiB VM, 90 s child,
1800 s per stage. Keep all per-track data local.

## Result at 4c543ce08e844f11f17dd8db03bbfedfed3a5fba

Rekordbox 7.3.0 imported four neutral WAVs in one batch (488 to 492
tracks). Automatic analysis ran with the same saved mode 0 and range 1
as S389. The UI did not confirm the numeric limits. All four chart
rates were 182–188 BPM. Rekordbox returned exactly half on every track,
91–94 BPM, within 0.1 BPM of each S387 proposal. This includes all
three retained proposals and the one withheld by S390. Zero chart votes,
zero other rates and zero unknowns at 1% tolerance.

All four DAT/EXT pairs passed. All 16 waveform quarters peaked at zero
lag with minimum correlation 0.691. The original PCM hashes matched.
Replaying S391 and the 15 S389 cases reproduced both score files byte
for byte. The shared reader now accepts cohort-specific inputs.

These four disagreements are compatible with a range ceiling. Neither
the preferred musical pulse nor a ceiling is established. Preserve
the S390 rejection and S341. Next isolate the range effect using the
same four tracks under a verified range covering both rates if available.
If unavailable, use matched speed changes spanning the suspected limit
and check whether the selected octave flips at a common boundary.

## Reproduction

Use the S389 environment in a fresh private output directory. Set s390
to the pinned transfer directory and usbanlz to the local analysis root.
152 tests passed. Preparation took 8.31 s (92688 KiB peak RSS), collection
20.46 s (57360 KiB), scoring 2.61 s (274956 KiB).

```sh
export PYTHONPATH="$tools" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s391_reference.py" "$s390" --prepare
# After automatic analysis of import/
timeout 1800 python "$tools/apta_s391_reference.py" "$s390" --collect "$usbanlz"
timeout 1800 python "$tools/apta_s391_reference.py" "$s390"
```

Private scores SHA-256
`6488994c676f190fca2afa9d71e1416a5efa82c95f947be4924196c12c27ffae`.
