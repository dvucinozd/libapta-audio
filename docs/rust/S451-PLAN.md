# S451 · Where triple-meter grids disappear

Host diagnosis only on ab700a73, pinned S341 analyzer and S450 data.
No algorithm, threshold, model, published result, holdout or board change.
Hypothesis: winning lag often selects a subdivision or multiple before
phase or meter can act. Test all 740 exposed S350 clips and all 16 GMD
train controls from S450B. Keep unknown clip meters and failed MIDI sync
separate. Report the 50 and 665 known references, plus complete steady
subsets. No inference of full-song, genre or performer independence.

Use S405 on a temporary Rust copy. Log all lag strengths, first failed
phase checks and existing terminal branches. Verify PCM and byte-identical
stdout against frozen rows and control on each replay. Freeze before
scoring. Stop on mismatch. One worker, 3 GiB VM, 1800 s per stage,
300 s build, 90 s per child. Retry implementation errors only.

Keep original tempo (within 1%), grid and joint grades. Partition in
order: no BPM, wrong rate, correct BPM only, ungraded grid, failed grid,
no meter on passing grid, wrong numerator, wrong bar, joint pass.
Also report routes independent of rate correctness. Distinguish ratios
1/2, 2, 1/3, 3, 2/3, 3/2, 3/4, 4/3 within 1% relative and other.
Compare reference to continuous first search centre (±2.5%); this is
not the exact discrete-bin support. Count best lag within 1% of reference
and >=0.14, rank by strictly greater scores plus one. Report first refined
tempo separately. Reference-dependent checks cannot select a tempo.
Recheck S446 aggregate and S450B. Preserve beat-only and close S449.
