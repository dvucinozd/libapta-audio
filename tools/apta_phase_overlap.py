# SPDX-License-Identifier: Apache-2.0
"""Opt-in S354 host diagnostic for S341 WAV results. No reference inputs."""

from bisect import bisect_left
from dataclasses import dataclass, replace
from statistics import median


@dataclass(frozen=True)
class Delivery:
    bpm_x100: int
    meter: int
    # S341 time in milliseconds, phase (65535 if unknown), local BPM x100.
    beats: tuple[tuple[int, int, int], ...]


def windows(frames: int) -> list[tuple[int, int]]:
    """Half-open source frame intervals, including a possible partial quarter."""
    if frames < 4:
        raise ValueError("need four quarters")
    return [(i * frames // 4, (i + 2) * frames // 4) for i in range(3)]


def _nearest(points, anchor):
    i = bisect_left(points, anchor)
    return min(points[max(0, i - 1):i + 1], key=lambda x: abs(x - anchor))


def _pair(parent, left, right, rate):
    (start_a, end_a, a), (start_b, _, b) = left, right
    if not a.beats or not b.beats:
        return {"status": "missing"}
    tempi = (parent.bpm_x100, a.bpm_x100, b.bpm_x100)
    if min(tempi) <= 0 or max(tempi) * 100 > min(tempi) * 101:
        return {"status": "rate"}
    period = 6_000_000 / parent.bpm_x100
    begin = start_b * 1000 / rate + period
    end = end_a * 1000 / rate - period
    anchors = [ms for ms, _, _ in parent.beats if begin <= ms < end]
    if len(anchors) < 6:
        return {"status": "short"}

    # Keep fractional millisecond origins until after the phase comparison.
    def offsets(start, result):
        points = [start * 1000 / rate + ms for ms, _, _ in result.beats]
        return [_nearest(points, t) - t for t in anchors]

    def distance(delta):
        return abs((delta + period / 2) % period - period / 2)

    x, y = offsets(start_a, a), offsets(start_b, b)
    between = median(distance(u - v) for u, v in zip(x, y, strict=True))
    errors = [median(map(distance, values)) for values in (x, y)]
    reject = between <= 35 and min(errors) > 70
    return dict(status="reject" if reject else "keep", anchors=len(x),
                between_ms=between, parent_ms=errors)


def check_overlap(parent: Delivery, frames: int, rate: int, analyze):
    """Call analyze(start_frame, stop_frame) on the same PCM as parent.

    Each callback returns a Delivery relative to its own window. An
    abstention has no beats. Propagate analyzer errors to the caller.
    """
    if not parent.beats:
        return parent, []
    if rate <= 0 or parent.bpm_x100 <= 0:
        raise ValueError("invalid sample rate or tempo")
    parts = [(lo, hi, analyze(lo, hi)) for lo, hi in windows(frames)]
    pairs = [_pair(parent, a, b, rate) for a, b in zip(parts, parts[1:])]
    if any(p["status"] == "reject" for p in pairs):
        return replace(parent, meter=0, beats=()), pairs
    return parent, pairs
