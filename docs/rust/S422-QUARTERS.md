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
