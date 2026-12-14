# S409 native abstention audit

Parent c9580a6. Host diagnosis on all 103 exposed S408 inputs. No
selection, relabeling, training, threshold change, firmware or deployment.
Determine where S341 loses phase support and where it finally stops.
Test whether the last gate alone accounts for missing usable tempos.

Replay the S405 executable on verified original PCM. Require identical
S408 raw stdout and all five original delivery traces. Count direct
lag/frequency stops, first phase rejection leading to harmonic retry,
second phase rejection leading to quarter checks, and mutually exclusive
terminal reasons. Keep ambiguous phase distinct from rejected phase.
Record the first failed quarter using the accepted prefix length.
A spread failure follows all four quarters.

For quarter entries replay the pinned S407 shadow probe to inspect
all four parts around the native fundamental even after the first
failure. Validate the first peak against S405. Count missing interior
peaks and low power (<0.02) on interior peaks. Report the first failing
quarter separately from all affected quarters. No inference about
unobserved quarters from early exit alone.

Freeze before reference access. Reproduce S408 scores. Separate 82
stable-map abstentions, 16 unsupported abstentions and five deliveries.
Compare fundamental and retry at S386 1% tolerance, including half and
double as errors. Report S406 first-scan access and shadow top-three
refined coverage among quarter entries to distinguish upstream errors
from lost reference-aligned rates. No reference-supported tempo
constitutes phase or grid acceptance. Stop on any integrity error,
preserve failures and retry after repair only. One worker, 3 GiB VM,
90 s children and 1800 s stage. Keep all individual data private.
