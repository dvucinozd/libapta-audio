# S456 · Weighted ranking at raw peak locations

Parent c11583b62b91fd266501c53a5c7016321cb78c2e. Host-only upper bound
on exposed S455 clips. Hypothesis: keep all S453 supported hits and
recover a majority (at least seven) of the 13 raw-only triple cases.
Reject if either fails. Success permits only a separate development audit.
Do not change the S341 winner, firmware, prior, grid or meter policy.

Pin S455 vectors 9c3a4997113c7c55c32dc18c077027538b9781be575de512e8712b4401f55837.
Recompute S453 positive local maxima for both vectors, preserve the
weighted winner first. Rank raw maxima by descending weighted score at
their original lag, smaller lag on ties. Use S453 strict separation
(39 times larger lag > 41 times smaller lag) against all accepted windows.
Accept at most two extras. No padding. Freeze twice on 740 ordered
inputs before loading labels. No new audio, model or holdout.

Verify S455 report, S453 lists and S454 support. Primary paired counts
on 26 triple and 537 quadruple supported clips. Report source, ranks,
gains and losses vs S453, first-hit preservation, raw-only coverage and
exclusions. For each raw-only miss classify as overlap if every reference
peak conflicts with a retained window, otherwise budget. For S453 losses
separate absence of raw reference peaks from overlap and budget.
Use S454 continuous ±2.5% reference windows throughout. Reference-based
coverage cannot measure final selection, BPM, grid or meter accuracy.

One worker, 3 GiB VM, 1800 s per stage. Commit clean implementation
after synthetic checks. Pin private shortlist before repeated scoring.
Integrity or resource failure invalidates the run. Only documented
technical repairs allowed. No tuning or musical retries. Aggregates only.
