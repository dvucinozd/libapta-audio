# S379 reference rate audit, 2026-12-14

Parent 7263a73. Close this reference check without changing S341 or
historical scores. Use the same PCM hashes and estimators as S366 and
S370. All nine BPM-only S356 results, two octave disputes from S377
and 17 previously frozen S366 grid controls are distinct by PCM.
S341 abstained on both S377 cases. No new training, listening or
reserved data. Training overlap is unknown. Model agreement does not
establish ground truth.

Fit seconds versus beat index in each time quarter for each estimator.
Require six events spanning half that quarter and all four rates within
2% of their median. Both model medians must be within 1% of a source
to support it. This compares tempo only.

| Group | Both sources | APTA only | DAT only | Split | Insufficient |
|---|---:|---:|---:|---:|---:|
| Passing grids | 13 | 0 | 0 | 0 | 4 |
| Matching BPM only | 5 | 0 | 0 | 0 | 1 |
| Disputed BPM only | 0 | 0 | 1 | 1 | 1 |
| Experimental fills | 0 | 1 | 0 | 0 | 1 |

Both models support the half-rate S377 proposal. On double tempo only
one estimator qualifies and favors the proposal. This weakens the
reference-based octave diagnosis but cannot rescue S378 coverage.
Of three disputed S341 outputs one has dual evidence against it, one
has conflicting votes and one has insufficient evidence. No disputed
S341 BPM-only result received dual support.

## Replay

S366 private environment, one CPU worker, 3 GiB VM, 90 s decode and
1800 s stage limits. Use a new private directory. Features took 751.93 s
and 2189648 KiB peak RSS, DBN decoding 30.76 s and 1984952 KiB.
Repeated scoring matched and 109 tests passed.

```bash
set -e
for stage in features events; do
  timeout 1800 python "$tools/apta_s379_capture.py" "$base" "$stage" </dev/null
done
sha256sum events/*.json > frozen.sha
python "$tools/apta_s379_score.py" "$base" "$(sha256sum frozen.sha | cut -d' ' -f1)"
```

| Private artifact | SHA-256 |
|---|---|
| protocol.md | dc4c26471146f21f23635685d91ec463bcb8843a168342749d21b8b83e272d29 |
| frozen.sha | f3577d2589d6c483a17536dd9f4a79866a75824b127175afdf08c41c78f62263 |
| scores.json | 02147dcc04ac3803c89aefe33315a91fa44d16be4cf08811b7c0ea8048da9756 |
