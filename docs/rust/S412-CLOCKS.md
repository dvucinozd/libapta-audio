# S412 corroboration of centered tempo additions

Parent 95829c4. Test whether both frozen S379 models support the
chart or the proposed tempo on the ten octave disagreements. Include
the 22 matches and two unsupported charts. Use all 34 S411 additions
in archive order, selected by delivery alone. Exposed development
audio, model training overlap unknown. No holdouts or training.

Use the S405 decoder and S366 CPU pipeline on hash-verified stereo
48 kHz PCM. Freeze events before loading chart scores. Replay S411
unchanged. Use S379 beat rates, four quarters with six or more beats
spanning at least half the quarter, all rates within 2% of their median.
Require both models within 1% of a clock to corroborate it. Report
both, either alone, neither/split and missing stability. On unsupported
charts test only the proposal and keep the chart unknown.

One worker, 3 GiB VM, 90 s decode, 1800 s per stage. Stop on any
identity, coverage, resource or replay failure. Preserve failed attempts,
retry only integrity repairs. No new selector, relabeling, tuning,
promotion, or change to S341. Keep individual evidence private.

### Recovery plan before scoring

The initial capture pace projects beyond the 1800 s limit. Keep that
limit and mark a timed-out attempt incomplete. Permit one separate
1800 s continuation for the missing suffix only, before any scoring.
Preserve the first attempt, pin the complete prefix by manifest, check
the installed weights, feature hashes, PCM order and event integrity,
and join in a new directory. No inference or selection changes. Stop
if incomplete or any check fails. Redirect stdin from /dev/null.
