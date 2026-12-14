# S407 normalized power and quarter stability

Parent aaa9c3c. Host diagnostic on the same exposed 94 S406 inputs.
Test if a lower native peak is a safer tempo-only choice when stronger
across the whole song and every quarter. No training, tuning, reference
routing, grid changes, firmware or new acceptance claims.

Replay all S406 peaks and native outputs exactly. In the temporary
Rust harness compute 2*peak power/(bin count*energy) on the same
windowed third channel for each full scan and four S341 quarters.
For each candidate scan ±1% around its S406 refined millibpm in
each quarter. Keep the S341 interior-peak and 0.02 energy requirements,
40–300 BPM and four-quarter spread at most 1% of their mean. Record
all powers including boundary winners. Zero energy counts as zero.
Use the original S406 full rate for comparison and any shadow proposal.

Freeze the following rule before measurement. Only a stable, in-range
runner-up strictly strongest among all candidates in all five power
comparisons may replace a tempo-only output. Ties or incomplete support
keep S341. Keep grids unchanged and count hypothetical overrides there
separately. Also report full-power winner alone and reference-candidate
stability for attribution. Freeze decisions before reading references.
Reproduce S406 scores and use the same 1% tolerance, including when
more than one candidate could agree. Report both corroborated disputes
separately. Pass requires at least one corroborated correction, no lost
correct BPM, no other incorrect or unsupported changes and unchanged
grids. No retuning on these data. Independent transfer still required.

One worker, 3 GiB VM, 300 s build, 90 s per child, 1800 s per stage.
Retain failed artifacts and repair only integrity failures. No individual
scores or private inputs in Git. Extra scans bypass device work budgets.
