# S466 · Reject interpolated phase recovery

[Protocol](S466-PLAN.md) · [Results](S466-RESULTS.json)

The frozen host retry failed both objectives. Preserve S341 and the S464
playback clock. Do not widen the 50 ms radius or tune on the failures.

S365 04 remained at 102.84 BPM without a grid on both 44.1 kHz inputs.
Both 48 kHz paths retained 102.89 BPM and 422 beats. All 16 S365
comparisons including the other three tracks retained identical rounded
BPM and beat timestamps. Refining both shared and local peak positions
did not produce a supported replacement at the target rate.

| Exposed control | Correct before / after | Wrong before / after | BPM only before / after | Neither |
| --- | ---: | ---: | ---: | ---: |
| 59 DJ projections | 45 / 45 | 5 / 6 | 4 / 3 | 5 |
| 119 Rekordbox DAT | 43 / 43 | 9 / 9 | 9 / 9 | 58 |

The original 102 grids kept every timestamp and displayed BPM. The one
new DJ grid had passing tempo (0.06 BPM absolute error) but beat F1 of
zero against the projected clock. This is a development veto. The projection
does not independently establish each true beat. No meter, acceptance,
firmware or device timing claims.

## Reproduction

Frozen host source 0a3aa92ddda1b5464ba027b8c52e26fe6fbbac58. Use the
S446 Ubuntu environment including base, audio, labels, offline Cargo,
one worker, 3 GiB VM per process and private empty output directory.
Rust 1.95 and FFmpeg 6.1.1. The preflight archive needed a test fixture
from the same pin. Boundary and 120 BPM synthetic tests passed before
real capture. The Rust helper is injected into a temporary copy only.

```sh
export CARGO_BUILD_JOBS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
timeout 1800 python tools/apta_s466_capture.py "$base" "$audio" ../outputs/s365-clock/import "$out/pairs.json"
digest=$(sha256sum "$out/pairs.json" | cut -d' ' -f1)
for i in a b; do
  timeout 1800 python tools/apta_s466_score.py "$base" "$labels" "$out/pairs.json" "$digest" > "$out/$i.json"
done
cmp "$out/a.json" "$out/b.json"
cmp "$out/a.json" docs/rust/S466-RESULTS.json
```

Private pairs SHA-256 `3d229e85744deb5655d413e03a028bac35a1eaf63529985410aab4b850f54745`.
Capture 511.12 s, peak 396592 KiB. Scores 8.37 and 6.17 s, peak
65372 KiB, byte-identical. Frozen S429 reference report reproduced.

## Next

S467 should connect the S464 reader to a bounded stopped-deck media
owner adapter behind an opt-in switch. Host-test imported field priority,
read offsets, PLAY cancellation, late I/O and stale generation rejection.
Keep the S365 04 abstention. Measure P4 cost separately later.
