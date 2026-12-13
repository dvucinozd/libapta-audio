# S354 overlapping phase and S355 full-context check

**Reject activation.** The host check preserved every passing grid
but missed all eight failed grids on the paired WAVs. It correctly
withheld two grids on the larger development set. Keep S341.

## S354 paired results

| Group | Grids | Passes kept | Passes with comparable windows | Failures with comparable windows | Failures suppressed |
|---|---:|---:|---:|---:|---:|
| S352/S353, 80 inputs | 47 | 39/39 | 34 | 8 | 0/8 |
| S350, 740 inputs | 341 | 253/253 | 216 | 54 | 2/87 |

The 740 include one grid without complete reference support. It was
unchanged. No BPM changed. Among the eight full WAVs all five
published grids survived, three with comparable windows. Counts
include related excerpts and cannot be interpreted as independent
songs. Lack of comparable windows preserves the original decision
without confirming it.

The two withdrawals preserved reference-correct BPM and removed
beats and meter. The agreeing windows differed by median 10.0 and
2.875 ms respectively, while their distances from the original were
195/205 and 285.125/285.25 ms. On the eight paired failures the 15
comparable pairs differed by at most 33 ms and neither window's
median distance from its parent exceeded 45.5 ms. The same analyzer
can repeat a wrong phase or local rate on nested excerpts.

## Frozen rule

Host-only [implementation](../../tools/apta_phase_overlap.py) and
[tests](../../tools/tests/test_phase_overlap.py). Baseline 305847e2,
S341 traced control. For a delivered grid, call check_overlap with
a Delivery and an analyzer for half-open source frame intervals.
Return window-relative timestamps from the same PCM. No labels,
positions from other recordings or centered candidates enter the rule.

Analyze three half-length windows starting at quarters zero, one
and two. For each adjacent pair require all three rates within 1%
and six parent beats in the overlap after trimming one period from
each edge. At each anchor find the nearest window beats in source
time. Compute circular distances modulo the parent period. Withdraw
the grid if either pair has median mutual distance at most 35 ms
and each window differs from the original by median over 70 ms.
Return the original BPM, empty beats and zero meter. Missing grids,
short overlaps and incompatible rates provide no vote. Analyzer
errors propagate. Abstentions and BPM-only parents require no work.

Require at least one failed paired WAV grid removed, no lost pass,
no changed BPM or unsupported withdrawal. Use frozen [WAV](PRODUCT-PAIRED-TEMPO-20261213.md)
and [clip](PRODUCT-MISSING-RESULTS-20261213.md) scores after freezing
predictions. No fitting, reserved data, independent transfer or P4 run.

## S355 post-score diagnosis

Compare each of the 42 published excerpt grids against the original
full-file prediction cropped to the same timestamps. Use S309 rate
and whole/quarter F1 gates. Of 34 correct excerpts, 31 agreed with
a full grid and three lacked one. Both failed excerpts with full grids
disagreed. Six other failures came from a file delivering tempo alone.
A missing full grid cannot justify suppressing all excerpt grids.
Full predictions are diagnostic comparisons, not references.

In ruzina-apta 05927a0c both apta_preview.rs and apta_preview_pipeline.rs
check verify_eof before final grid analysis. Excerpts were separate WAV
inputs here. Their grids do not represent interim full-file deliveries.
This was source inspection only. Test full-song errors using additional
complete reference tracks. All five full grids here already pass,
so this set cannot demonstrate a full-song fix. Do not tune tighter
thresholds against these observed errors.

## Reproduction

Private WSL rust-rewrite/s354-20261213 retains protocol.md, lock,
run.py, outputs.sha, audit.py and context.py. Use a fresh copy and
S352 environment. Run run.py with data root, S342, S349, S350 and
S352 directories then paired or clips. Verify hashes before audit.py
with S350 and S352 directories, then context.py with S352. The 141
and 1023 window replays took 15.49 and 23.08 s, peak RSS 215492
and 36520 KiB. Sequential 2 GiB limit, 900 s per cohort, 60 s per
child. No firmware timing inference. Run the synthetic checks with
python -m unittest discover -s tools/tests -p test_phase_overlap.py.

| Artifact | SHA-256 |
|---|---|
| S354 protocol | e69de637430f6884619c67838218a0b99ce0dbfc9f303c4c5683653fa68a7273 |
| Control | 2e95918c1734555788e2ae87fd3d305b746ab77b242950c9ecefaf40417f7017 |
| Phase module | 952e3f0081a70c063b9e6672f97694c8e8892be3090f579e2c86f28e7e00f156 |
| Constructor | a35e6b58088763288909278904bacd2c84447c8f84bcaf7da56ce5bfec13f6c9 |
| outputs.sha | a5f879b487497120717711d8b8caba7d9836bbf793fdffee7abf329d4c9bc1ad |
