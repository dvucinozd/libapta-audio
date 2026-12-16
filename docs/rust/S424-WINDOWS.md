# S424 quarter window diagnostic

Parent 48c1adc060498b4933d2f4edaf95059ee35bc4e2. Test whether the
whole-song mean or Hann taper hides local pulse evidence. Replay
S422 and S423 on their exact 402 + 59 spent inputs. Same exposure
and unknown artist overlap. No training, reserved data or device.
Require all prior raw outputs and traces to reproduce. No grid or
meter changes. Preserve S341 deliveries by construction.

Only after both phase attempts fail, measure all four combinations
of global or quarter mean and global or quarter periodic Hann on the
original third channel. Freeze the first rate, quarter geometry,
±1% search, interior peak, 2% energy and 1% agreement. Use S422
first rate for two or three supported quarters and S341 mean for
four. Global/global must reproduce support and refined rates.
Record normalized energy, local periods and search work. Compare
first and supported mean errors diagnostically only.

Freeze all traces before grading with S420 and S423 clocks at 1%.
Report new matches, errors, unknowns and losses by cohort versus
S422. Require no lost or changed prior results, no wrong or unknown
addition and a correct gain outside S356. No gain ends window work.
No promotion or retuning. One worker, 3 GiB VM, 300 s build, 90 s
children, 1800 s per stage. Stop on integrity failure, preserve
attempts, retry only repairs. Keep source records private.

## Result — stop quarter-window experiments

All 461 PCM identities, raw S422/S423 outputs and traces replayed.
Global/global reproduced supported quarters and their f32 rates.
All 153 S341 deliveries bypass the proposed replacement. The 11
extra S422 rates on S356 are protected separately. Each row below
is a shadow comparison against those 164 results.

| Mean | Hann | S422 gains kept | Lost | New correct | New wrong | New unknown |
|---|---|---:|---:|---:|---:|---:|
| Global | Global | 11 | 0 | 0 | 0 | 0 |
| Global | Quarter | 6 | 5 | 0 | 1 | 0 |
| Quarter | Global | 11 | 0 | 0 | 0 | 0 |
| Quarter | Quarter | 6 | 5 | 0 | 0 | 0 |

All changes occurred on S356 (119 songs, 72 previous deliveries).
Every variant kept these delivery/abstention counts elsewhere:
S386 12/32, S387 7/25, S390 5/21, S402 9/69, S408 5/98 and DJ
54/5. No external gain in 250 opportunities. Do not combine the
two losses of five as independent cases.

For the 11 gains, median absolute error against DAT was 0.128 BPM
for the unrounded first estimate and 0.130 for the displayed rate.
The global/global supported mean was worse at 0.360 BPM. Its 27
supported quarter periods had median absolute error 1.252 ms
(maximum 4.803 ms). Local centering alone left 26 periods and
mean-rate error 0.366 BPM. The local Hann alternatives kept just
20 and 19 periods. Their lower median displayed error on six
survivors cannot establish improvement on all eleven.

For the five DJ abstentions, global/global median normalized energy
was 0.074% across 20 quarters, maximum 1.113%. A local Hann raised
the maximum to 2.013% or 2.024% depending on centering. Only one
quarter cleared all tests in each case. Its period error was about
0.106 ms but no song supplied two supporting quarters. Each mode
searched the same frequency bins (median 40 per S422 gain and 65
per missing DJ song, maxima 68 and 82, excluding refinement).
Each shadow repeats windowing and search, using a host-only copy
of the original bins. No P4 budget or latency inference.

Keep S341. Close this route without threshold changes. For S425
separate candidate availability from selection among existing
top-three rates. Start with the 30 unreachable and three wrong
first selections on S356. Measure correct switches, harm to good
first choices, unresolved cases and validation outside S356.
Keep reference-assisted ceilings separate from label-free decisions.

## Reproduction

Capture 9f347e2231bd1d58560986f7b895ccdd1b26324c and scorer
baaeb652d4aec394fcdba30d82e21d092aa586ca. Same WSL environment
and original audio as S423. Run in an empty private folder.
Capture including offline release build took 760.94 s at 341904 KiB
peak RSS. First grade 9.13 s at 109652 KiB. Both grades identical.
All 245 Python tests passed.

```sh
timeout 1800 python "$tools/apta_s424_capture.py" "$base" "$audio" > log
for out in score check; do
    timeout 1800 python "$tools/apta_s424_score.py" "$base" "$(tail -1 log)" "$HOME/apta-dev/dj-final/frozen-labels.csv" "$out.json"
done
cmp score.json check.json
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

| Private artifact | SHA-256 |
|---|---|
| Probe | 14e91c819ddca277f0dacd2fd0a1d0e2891565ea514a9dfa1401117a847f6db2 |
| Capture | cfba4d32062820ed4ea6920f52436f51288d644c14360e62ad7bfdbd46605a05 |
| Scores | 3448ef3fdc0ff6ebce2a3197228e1cc5d53f7d2950d74ef2ff9fe8d885461318 |
