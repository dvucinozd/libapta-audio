# S421 S356 native stop attribution

Parent 0f66401ddb8dcb33b532d034ec9f6916c35e86c3. Determine whether
S356 abstentions resemble S409 on S408. Separate the first scan's
access to the reference, winning frequency and terminal stop. Compare
native S407 shadow scans with the different S398 diagnostic ranking
and S399 proposals. Preserve all original scores and deliveries.

Replay all 119 exposed S356 inputs with pinned S405 trace, requiring
source, PCM geometry, hashes and exact S341 stdout. Protect all 61
deliveries. On each of the 58 abstentions with a first frequency,
require S407 output parity and first-scan identity. Verify completed
quarter prefix and failed quarter where applicable. Keep earlier
stops explicit. Freeze traces before opening references.

Use S420 DAT and EXT validation, S406 scan bounds and S386 1% grade.
Report first-scan access, first and harmonic matches, top-three
shadow matches, S398 ranks and S399 decisions against stop position.
Reference-assisted counts are diagnostic ceilings only. No fallback
or threshold changes. One worker, 3 GiB VM, 90 s children and 1800 s
per stage. Preserve failed attempts, stop on integrity failure, retry
only repairs. Keep individual traces private. No firmware or holdout.

The initial capture at 0205a87 stopped after three completed rows.
The S407 parser also needs the archived raw output for its grid
bypass check. Preserve the incomplete attempt, supply that field
and restart all 119 before any grading. No scoring or DSP changes.

## Result — two distinct bottlenecks

All 119 source and PCM checks passed and every S405 stdout matched
S341 byte for byte. All 61 deliveries stayed intact. The remaining
58 reached both frequency scans and then quarter validation. S407
reproduced the output, first estimate and stopping quarter on all 58.

| First search vs DAT | Energy stop | Boundary stop | Total |
|---|---:|---:|---:|
| Outside reachable band | 23 | 7 | 30 |
| Reachable but winner disagreed | 2 | 1 | 3 |
| Winning tempo matched | 19 | 6 | 25 |
| Total | 44 | 14 | 58 |

Quarter checks use the original fundamental. The harmonic estimate
matched on 24 of the 25 first hits and none of the 33 misses. S341
stopped at quarter one on 50, quarter two on two, quarter three on
two and quarter four on four. All eight reaching quarter two had a
correct first estimate. S409 found zero first hits on 82 supported
S408 abstentions. Its access diagnosis only partly transfers here.

### Candidate availability

Rows are the first matching S407 scan by native weighted lag rank.
Only the first is the actual native choice. Columns are the first
matching S398 local-window rank, independently replayed.

| Native / local | First | Second | Third | Missing |
|---|---:|---:|---:|---:|
| First | 24 | 0 | 0 | 1 |
| Second | 12 | 2 | 0 | 0 |
| Third | 1 | 0 | 0 | 0 |
| Missing | 9 | 4 | 2 | 3 |

Native scans contained the DAT clock on 40/58, S398 on 54/58 and
either on 55/58. These ceilings require labels. All seven S399 proposals
matched DAT and S398 rank one. Six were native first hits and one a
second hit. Five stopped on energy and two at a boundary. Five stopped
in quarter one, one in quarter two and one in quarter four.

### Exploratory checks after scoring

Requiring the first native estimate within 1% of the first S398 rate
would select 27. Both matched DAT on 23, only the native estimate
matched on one and neither matched on three. Reject agreement alone.

S407 evaluated the remaining quarters offline after the native stop.
Count each quarter with an interior peak and normalized power at least
0.02 at the first native candidate. This does not test agreement of
the surviving refined tempos.

| First estimate | 0 passing | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Matches DAT | 12 | 2 | 6 | 5 | 0 |
| Disagrees | 31 | 2 | 0 | 0 | 0 |

No reference-matching shadow candidate passed full S407 stability.
The 11 with two or three supported quarters are a post-hoc lead.
Do not relax production gates. Next register a single BPM-only
fallback simulation after abstention, requiring at least two supported
quarters and agreement of all supported rates within the native 1%
spread. Preserve the native first estimate and require zero incorrect
or unsupported additions. Test all six S420 cohorts, with S356 marked
discovery and every prior delivery protected. Check S408 as a negative
control. No grid or meter from this route. Keep S341 unchanged.

## Reproduction

Capture c6584ba7eabdc448eae61f3c25a0143b77f44a9e and scorer
1fd75bab00019369a111d981eb44770f62b8c412. S420 WSL environment,
mounted original media and empty private output directory. Both
trace executables are pinned in the capture script. 234 tests passed.
Capture took 226.47 s at 177848 KiB peak RSS and first grading
6.73 s at 54560 KiB. Two scoring runs were byte-identical.

```sh
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
timeout 1800 python "$tools/apta_s421_capture.py" "$base" > log
for out in score check; do
    timeout 1800 python "$tools/apta_s421_score.py" "$base" "$(tail -1 log)" "$out.json"
done
cmp score.json check.json
```

| Private artifact | SHA-256 |
|---|---|
| Capture | 10292169c85c29c9ac74bae755ee9ff8ed976d7512299393f4d4f8c6d663fd98 |
| Scores | 14f29c5dbdb54fb83bff89a03013fb10753deb21ebf2544bacf13d4bc618ad96 |
