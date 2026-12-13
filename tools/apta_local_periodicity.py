# SPDX-License-Identifier: Apache-2.0
"""S361 host-only periodicity diagnostic. Not enabled in product analysis."""

from dataclasses import dataclass

import numpy as np


RATIOS = (1, 0.5, 2 / 3, 0.75, 4 / 3, 1.5, 2)
WINDOW = 1200  # 12 seconds of 100 Hz flux


@dataclass(frozen=True)
class Evidence:
    windows: int
    supported: int
    median_power: float
    median_rival: float

    @property
    def passes(self):
        return self.windows >= 2 and self.supported * 5 >= self.windows * 3


def _measure(section, basis):
    last = len(section) - WINDOW
    if last < 0:
        return Evidence(0, 0, 0.0, 0.0)
    starts = list(range(0, last + 1, WINDOW // 2))
    if starts[-1] != last:
        starts.append(last)
    frames = np.stack([section[s:s + WINDOW] for s in starts])
    frames -= frames.mean(axis=1, keepdims=True)
    hann = np.hanning(WINDOW)
    energy = ((frames ** 2) @ hann) * hann.sum()
    spectrum = np.abs((frames * hann) @ basis) ** 2
    power = np.divide(spectrum, energy[:, None], out=np.zeros_like(spectrum),
                      where=energy[:, None] > 0)
    target = power[:, 0]
    rival = power[:, 1:].max(axis=1)
    votes = (target >= 0.01) & (target >= 1.25 * rival)
    return Evidence(len(starts), int(votes.sum()), float(np.median(target)),
                    float(np.median(rival)))


def periodicity(flux, millibpm):
    """Measure a fixed rate and its rivals in each third of a 100 Hz envelope."""
    samples = np.asarray(flux, dtype=np.float64)
    if samples.ndim != 1 or not np.isfinite(samples).all() or len(samples) > 60001:
        raise ValueError("invalid envelope")
    if not 40000 <= millibpm <= 300000:
        raise ValueError("unsupported rate")
    angle = -2j * np.pi * millibpm / 6_000_000
    basis = np.exp(angle * np.outer(np.arange(WINDOW), RATIOS))
    return tuple(_measure(s, basis) for s in np.array_split(samples, 3))


def tempo_only(status, frames_48k, fundamental, harmonic, evidence):
    """Return additional centi-BPM or None. Never replace an existing delivery."""
    if status not in ("edge", "energy") or not 2880000 <= frames_48k <= 28800000:
        return None
    if not (40000 <= fundamental <= 300000 and 40000 <= harmonic <= 300000):
        return None
    if abs(harmonic - fundamental) * 200 > fundamental:
        return None
    if len(evidence) != 3 or not all(part.passes for part in evidence):
        return None
    return (fundamental + 5) // 10
