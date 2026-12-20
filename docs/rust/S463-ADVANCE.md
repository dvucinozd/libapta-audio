# S463 · Beat advance on variable-tempo performances

[Plan](S463-PLAN.md) · [Results](S463-RESULTS.json)

**Retain integration for later end-to-end testing.** All 34 previously
exposed Candombe performances had lower median absolute beat-count error.
In 2438 paired intervals the pooled median fell from 0.05018 to 0.02925
beats. The threshold of half a beat was crossed favorably 21 times and
unfavorably three times. Large errors fell from 23 to five. Eighteen
of 2456 candidate intervals lacked a rate and were excluded from both
methods. No additional reference gaps. Omitted counters are zero.

| Endpoint mean vs annotated rate | Pairs | Median before | After | Large before | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| Within 2% | 2417 | 0.04969 | 0.02892 | 3 | 2 |
| Outside 2% | 21 | 0.63919 | 0.27057 | 20 | 3 |

The rate split uses labels for diagnosis. It cannot route predictions.
Intervals overlap. Each advance is evaluated independently over 12 s.
The result does not locate the first beat, prove phase continuity over
a song, establish triple meter or validate device cost. No integration
into S341. End this experiment here and prioritize native MP3 input.

## Reproduction

Frozen source ca7af8dbb2e9234db0cf35a3ccc5412708ee7382. S462 private
WSL environment with the S380 capture, S373 audio identities and original
.beats archive. Run in an empty private directory with one worker.

```sh
set -eu
umask 077
ulimit -v 3145728
export PYTHONPATH="$tools" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in predictions repeat; do
  timeout 1800 python "$tools/apta_s463_advance.py" "$base" "$i.json"
done
cmp predictions.json repeat.json
digest=f5ee99396daca6cff2143bcd061280f71574bfe9fb1e43b6456caae0b797f272
for i in a b; do
  timeout 1800 python "$tools/apta_s463_advance.py" "$base" "$i.json" "$digest"
done
cmp a.json b.json
cmp a.private.json b.private.json
timeout 1800 python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
```

Construction 0.70/0.75 s, scoring 0.62 s twice, maximum 49456 KiB RSS.
Identical reports SHA-256
`d6363ec0aaf476facffedff6d73c3202a0af5d37616a943ee962f87cd8784ed5`.
341 tests passed. No holdout, training or board work.
