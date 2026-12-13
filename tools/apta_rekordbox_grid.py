# SPDX-License-Identifier: Apache-2.0
"""Read-only, full-track PQTZ reference checks for S341 host deliveries.

The caller must verify the recording match and time origin independently.
PQTZ positions identify a beat count per bar, not a time-signature denominator.
"""
from dataclasses import dataclass
import struct

from apta_phase_overlap import Delivery
from rekordbox_tempo_corpus import AnlzError, parse_anlz_bytes


@dataclass(frozen=True)
class Reference:
    duration_ms: float
    bpm_x100: int
    beats: tuple[int, ...]
    bars: tuple[int, ...]
    numerator: int | None
    supported: bool


def read_reference(data: bytes, frames: int, rate: int) -> Reference:
    """Parse a matched DAT after the existing tempo importer validates its tags."""
    if frames <= 0 or rate <= 0:
        raise ValueError("invalid PCM geometry")
    metadata = parse_anlz_bytes(data)
    pos, end = struct.unpack_from(">II", data, 4)
    entries = []
    while pos < end:
        kind, header, size = struct.unpack_from(">4sII", data, pos)
        if kind == b"PQTZ":
            if entries:
                raise AnlzError("ambiguous PQTZ")
            count = struct.unpack_from(">I", data, pos + 20)[0]
            if not count:
                raise AnlzError("empty PQTZ")
            entries = [struct.unpack_from(">HHI", data, pos + header + 8 * i)
                       for i in range(count)]
        pos += size

    valid = [(p, ms) for p, _, ms in entries if ms * rate < frames * 1000]
    beats = tuple(ms for _, ms in valid)
    if any(b <= a for a, b in zip(beats, beats[1:])):
        raise AnlzError("non-increasing beat positions")
    bars = tuple(ms for p, ms in valid if p == 1)
    numerator = None
    for m in (3, 4):
        if len(valid) >= 4 * m and all(
            p == (valid[0][0] - 1 + i) % m + 1 for i, (p, _) in enumerate(valid)
        ):
            numerator = m
    duration = frames * 1000 / rate
    supported = (
        len(beats) >= 16
        and (beats[-1] - beats[0]) >= 0.8 * duration
        and len({ms * 4 * rate // (frames * 1000) for ms in beats}) == 4
    )
    return Reference(duration, metadata.modal_tempo_x100, beats, bars, numerator, supported)


def _f1(estimate, truth):
    """One-to-one matching of ordered millisecond events at inclusive 70 ms."""
    i = hits = 0
    for ms in estimate:
        while i < len(truth) and truth[i] < ms - 70:
            i += 1
        if i < len(truth) and truth[i] <= ms + 70:
            hits += 1
            i += 1
    return 2 * hits / (len(estimate) + len(truth)) if estimate or truth else 0.0


def score(result: Delivery, ref: Reference) -> dict:
    """Keep unknown timing and meter support distinct from failed estimates."""
    beats = tuple(t for t, _, _ in result.beats)
    if any(b <= a for a, b in zip(beats, beats[1:])):
        raise ValueError("unordered grid")
    tempo_ok = abs(result.bpm_x100 - ref.bpm_x100) * 100 <= ref.bpm_x100
    meter_ok = result.meter == ref.numerator if ref.numerator else None
    out = dict(tempo_ok=tempo_ok, meter_ok=meter_ok, grid_ok=None,
               beat_f1=None, quarter_f1=None, downbeat_f1=None, joint=None)
    if not ref.supported:
        return out
    whole = _f1(beats, ref.beats)
    quarters = []
    for q in range(4):
        lo, hi = q * ref.duration_ms / 4, (q + 1) * ref.duration_ms / 4
        quarters.append(_f1([t for t in beats if lo <= t < hi],
                            [t for t in ref.beats if lo <= t < hi]))
    good = tempo_ok and whole >= 0.8 and min(quarters) >= 0.7
    out.update(beat_f1=whole, quarter_f1=quarters, grid_ok=good)
    if ref.numerator:
        down = _f1([t for t, p, _ in result.beats if p == 0], ref.bars)
        out.update(downbeat_f1=down, joint=good and meter_ok and down >= 0.8)
    return out
