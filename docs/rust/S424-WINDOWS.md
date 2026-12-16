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
