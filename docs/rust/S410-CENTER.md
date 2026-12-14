# S410 lag centering and prior ablation

Parent beea152. Host-only diagnostic on exposed S409 and S406 archives.
Hypothesis: a positive mean raises the correlation floor and lets the
125 BPM prior dominate ranking. Compare uncentered and centered
correlation, each with and without the unchanged native prior. Subtract
the full-track f32 mean of the mixed third channel before both lag
products and energies, separately from the unchanged Hann scan input.
Do not center the channels feeding grid or phase. Use native accumulation
order and require exact native winner and scan replay.

Run the 103 S408 tracks and 94 S406 controls. Keep the 82 stable
abstentions primary, 16 unsupported and five delivered separate.
For each arm keep S406 positive local peak ordering and run its exact
frequency search on up to three peaks. Count first search access within
1% including interpolation, first refined matches, and top-three
refined matches. Record failure of the original 0.14 winner gate.
Scans below that gate are diagnostic only. Primary metric is a first
refined match at an admitted winner. The top-three ceiling never implies
a selection. Report matched gains and losses against the weighted
uncentered control, including regressions on correct deliveries.
Compare median lag score before weighting as a floor diagnostic.

Require improvement on the 82 without a single lost control hit to
consider a subsequent end-to-end trial. No changed lags enter publication.
Preserve S341 stdout exactly. No interpretation as delivered grid or
tempo accuracy. No training, threshold tuning, formal holdouts or P4.
Single worker, 3 GiB VM, 90 s children, 300 s build, 1800 s stage.
Freeze before scoring. Preserve failed artifacts, retry only integrity
repairs. Keep all individual evidence outside Git.
