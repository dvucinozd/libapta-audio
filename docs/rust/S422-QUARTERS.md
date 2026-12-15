# S422 partial-quarter BPM experiment

Parent 5542f80990d4be2f8cec049f4963ca54803e6747. S421 suggests that
the first native tempo can be usable even after a failed quarter.
Test a single rule in a temporary Rust S405 build. No change to
normal builds, hardware, grid, meter, training or holdouts.

Keep all paths through harmonic retry. Only where S341 would abstain
at a quarter range, boundary or energy check, mark that quarter
unsupported and continue through all four with the same search,
interior peak and energy requirements. Keep cancellation and other
errors. Require two or three supported rates, with maximum minus
minimum at most 1% of their mean and mean within 40–300 BPM. Publish
the native first estimate as tempo only. With four supported rates
preserve the existing mean and rejection exactly. No subset choice.

Run all 402 S420 inputs once in archive order on identical decoded
PCM. Require all 99 prior stdout records byte-identical and no new
beats or meter. Freeze predictions before accessing S420 grades.
Cross-check S421 discovery and S409 negative control against their
quarter evidence. Report S356 separately, each other cohort, all
unsupported additions and remaining abstentions. Use S420 clocks
within 1%. Require at least one correct addition and zero wrong or
unsupported changes. No retuning. Exposed development audio only.
Passing permits further validation, no product or P4 acceptance.

One CPU worker, 3 GiB VM, 300 s build, 90 s children, 1800 s per
stage. Preserve failed attempts. Stop on integrity failure, retry
only repairs. Keep media and individual results outside Git.

## Result — development screen passed

All 11 new BPMs matched DAT within 1%. Six had two supported quarters
and five had three. All 99 S341 deliveries stayed byte-identical,
including three four-quarter results. No new grid, meter, incorrect
or unverified addition. Quarter evidence matched S421 and S409.

| Set | Inputs | Preserved | Correct additions | Still absent |
|---|---:|---:|---:|---:|
| S356 DAT discovery | 119 | 61 | 11 | 47 |
| S386 | 44 | 12 | 0 | 32 |
| S387 | 32 | 7 | 0 | 25 |
| S390 | 26 | 5 | 0 | 21 |
| S402 | 78 | 9 | 0 | 69 |
| S408 | 103 | 5 | 0 | 98 |
| Total | 402 | 99 | 11 | 292 |

S356 final coverage rose from 61/119 to 72/119 and matching rates
from 58 to 69. Worst new relative error was 0.917%. Four additions
overlapped S399 proposals. The 1% grade gives no synchronization
guarantee. Of 292 remaining abstentions, 288 had zero supported
quarters and four had one. All 245 prior abstentions outside discovery
had zero. No positive replication yet. Prior disagreements remain.

Next validate this exact binary on separate full DJ tracks with
verified clocks and native abstentions. Screen source and PCM overlap.
Require correct new deliveries outside discovery and no losses or
unsupported changes. Report finer tempo error separately. Keep S341.
Extra scans after early failures may increase latency. Cancellation
and timing under P4 audio load remain unmeasured.

## Reproduction

Capture d6d25e1e0c4272b17fd33656216f8e3af89861cc and scorer
1007aa7ca6bd64f23b696b7278dc25111bd2e83f. S421 WSL environment,
mounted original media and empty private directory. Rustfmt, two
Rust tests and 237 Python tests passed. A synthetic 120 BPM click
retained the original output. Build and capture took 694.90 s at
294552 KiB peak RSS. First grading took 6.93 s at 100048 KiB.
Two scoring runs were byte-identical.

```sh
rustfmt --edition 2021 --check "$tools/apta_s422_partial.rs"
rustc --edition 2021 --test "$tools/apta_s422_partial.rs" -o tests
./tests
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s422_capture.py" "$base" > log
for out in score check; do
    timeout 1800 python "$tools/apta_s422_score.py" "$base" "$(tail -1 log)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Rust probe | c093f9c6f0fb3c7417b187aa1886212300e9610128af2545216c9de07e76a896 |
| Capture | 8f19bd0d073d6e2cb7eacfddf184ce6ef8349f01edd8a501d18c1a2bf3cd847a |
| Scores | 785e177d549d75e3905dac5745eca19d48f84a1b8687ab8130e714a783335768 |
