# S461 · Phase advance from local tempo

Base 5cb357fd3d88cd169a05e64ff1438b437317be18. Offline paired diagnostic
on the four exposed S460 tracks. Bind S460 private capture and aggregate
by their published SHA-256. No reference clocks, new detector, audio,
tuning, automatic phase flip, grid publication, holdout or hardware.

Primary spacing 12 s (four 3 s hops). Pair only S460-supported local
endpoints with every path sample present. Intermediate weak phase
does not interrupt a rate integral. Report a stricter subset where all
five phases are supported. Count excluded gaps and weak endpoints.
Separate pairs with either endpoint flagged ambiguous from clear pairs.
Use adjacent 3 s pairs as an equivalence check only.

Observed centre phase in cycles is t * bpm / 60 minus the peak phase
relative to bin zero, with t = 6 + 3 * window index in seconds.
Subtract the trapezoidal integral of the five path rates from the
observed end-minus-start advance. Wrap once to the nearest cycle and
convert absolute residual using S460 mean endpoint period. Compare to
S460 distance on identical endpoints. Report <=50 ms agreement, paired
gains and losses, median absolute ms and counts within 0.1 cycles of
half a cycle (absolute wrapped residual >=0.4). These counts measure
internal consistency, not alignment with annotated beats.

Only consider further integration work if supplied gains exceed losses,
neither supplied track loses net agreement and no previously passing
control pair fails. Otherwise close this replacement without tuning.
No extrapolation across missing rates. Overlapping comparisons are
dependent. Preserve private detail. Synthetic tests and clean committed
source before real scoring. Repeat identical output with one worker,
3 GiB VM, 1800 s cap per run. Invalidate on integrity or resource failure,
document technical repairs separately.
