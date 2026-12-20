# SPDX-License-Identifier: Apache-2.0
"""Score frozen S466 outputs only after capture."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from apta_rekordbox_grid import Delivery
from apta_s341 import require, sha
from apta_s341_audit import delivery
from apta_s429_score import assess, report
from apta_s430_capture import archived
from apta_s446_score import references, S429


def grade(values, ref):
    beats = tuple((ms, 0, values[0]) for ms in values[1:])
    return assess(Delivery(values[0], 0, beats), ref)


def evaluate(base, labels, output, digest):
    data = output.read_bytes()
    require(sha(data) == digest, "capture")
    pairs = json.loads(data)
    expected = [(i, r) for i in range(1, 5) for r in (44100, 48000) for _ in range(2)]
    rates = Counter()
    for (i, r), (track, rate, a, b) in zip(expected, pairs["rates"], strict=True):
        require((track, rate) == (i, r), "rate order")
        require(len(a)-1 == [265, 417, 571, 422 if r == 48000 else 0][i-1], "control")
        rates["changed_grids"] += int(len(a) > 1 and a != b)
        rates["recovered"] += int(len(a) == 1 and len(b) == 423)
        rates["tempo_changes"] += int(a[0] != b[0])
    dj = archived(base)
    baseline = report(base, dj, labels)
    require(sha(json.dumps(baseline, sort_keys=True, allow_nan=False).encode()) == S429, "S429")
    with labels.open() as f:
        clocks = {row["track"]: row for row in csv.DictReader(f)}
    counts = {"dj": Counter(), "dat": Counter()}
    for (name, pcm, a, b), (group, frozen, ref, _) in zip(
            pairs["controls"], references(base, clocks, dj), strict=True):
        old = delivery(frozen["raw"])
        require(group == name and frozen["pcm"] == pcm, "identity")
        require(a == [old.bpm_x100] + [t for t, _, _ in old.beats], "S341 timestamps")
        before, after = grade(a, ref), grade(b, ref)
        c = counts[name]
        c["total"] += 1
        c["changed_grids"] += int(len(a) > 1 and a != b)
        c["lost_tempo"] += int(before["match"] and not after["match"])
        c["new_wrong_tempo"] += int(not before["bpm"] and after["bpm"] and not after["match"])
        c["tempo_changes"] += int(a[0] != b[0])
        for prefix, row in [("before", before), ("after", after)]:
            key = ("correct" if row["passed"] else "wrong") if row["grid"] else (
                "bpm_only" if row["bpm"] else "empty")
            c[prefix+"_"+key] += 1
        c["new_wrong_grid"] += int(not before["grid"] and after["grid"] and not after["passed"])
    require([counts[k]["total"] for k in ("dj", "dat")] == [59, 119], "inventory")
    veto = any(c[k] for c in counts.values() for k in
               ("changed_grids", "lost_tempo", "new_wrong_grid", "new_wrong_tempo"))
    return dict(rates=rates, controls=counts,
                passed=not veto and not rates["changed_grids"] and rates["recovered"] == 2)


if __name__ == "__main__":
    print(json.dumps(evaluate(*map(Path, sys.argv[1:4]), sys.argv[4]), sort_keys=True, indent=2))
