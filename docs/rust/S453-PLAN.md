# S453 · Three weighted peaks on exposed S451 traces

Parent 3ceeaad302d26ad220fa4a1cc24c68ffcc482f0c. Host diagnostic.
Hypothesis: three distinct weighted peaks can cover a majority of the
46 initial 3/4 misses and a majority of the 37 S452 double misses.
Stop this shortlist if either gain is at most half or any first hit is
lost. Passing would justify only a separate whole-song diagnostic.

Use the S452 pinned S451 trace and S452 paired file (SHA-256
57cf908d65c53873f6b61b83cabfb8a061f9c89a2bb2a7f89934c6116b60968d).
Construct using only the 122 weighted lag scores in order 19..140.
A local maximum is a positive plateau above both adjacent values,
ignoring absent neighbours. Represent it by its smallest lag. Sort by
decreasing score then increasing lag. Keep the original winner first.
Greedily accept up to two more peaks whose continuous ±2.5% search
windows do not touch or overlap any retained window (larger lag times
39 strictly exceeds smaller lag times 41). No score threshold or padding.
Treat an empty search as unavailable. Freeze private selections twice
before labels. Retain all local maxima for diagnostic ceiling only.

Use S452 targets for the first 756 entries only. Verify S452 aggregate
and ordered inputs, S341 winner parity, 50/665 clips and 4/11 drum
renders in 3/4 and 4/4 respectively. Exclude 25 unknown meters and one
unsupported alignment. Report first hit rank, any local peak, changes
among double misses and retained first hits. Hit uses S451 continuous
window abs(target / (5625 / lag) - 1) <= 0.025. Any-hit scoring uses
references and gives an upper bound, never a deployable decision.

One worker, 3 GiB VM, 1800 s per stage, repeat identical scoring.
Freeze clean source after synthetic tests. Integrity or timeout invalidates
the run. No musical retry, tuning, holdout, training, DSP or target change.
Use only aggregates in Git. These exposed inputs establish no independence.
