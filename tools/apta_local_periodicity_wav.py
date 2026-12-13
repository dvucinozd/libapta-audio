# SPDX-License-Identifier: Apache-2.0
"""Report S361 fixed-rate evidence for a complete 48 kHz stereo PCM16 WAV.

This diagnostic accepts explicit rates and never publishes to a consumer.
"""

import argparse
from dataclasses import asdict
import json
import wave

import numpy as np

from apta_local_periodicity import periodicity


def onset_envelope(pcm):
    """S346 mono positive log flux, normalized per band over the whole source."""
    if len(pcm) % 4 or not 0 < len(pcm) <= 600 * 48000 * 4:
        raise ValueError("invalid PCM length")
    mono = np.frombuffer(pcm, "<i2").reshape(-1, 2).mean(axis=1)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(mono, 960), 1920)[::480]
    win = np.hanning(1920)
    bands = []
    for start in range(0, len(frames), 1024):
        # Repeat one frame to preserve the derivative at chunk boundaries.
        block = frames[max(0, start - 1):start + 1024]
        spectrum = np.log1p(abs(np.fft.rfft(block * win)))
        delta = np.diff(spectrum, axis=0, prepend=spectrum[:1])[int(start > 0):]
        bands.append(np.add.reduceat(np.maximum(0, delta), [0, 6, 20, 80], axis=1))
    values = np.concatenate(bands)
    return (values / np.maximum(values.mean(axis=0), 1e-12)).mean(axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav")
    parser.add_argument("millibpm", nargs="+", type=int)
    args = parser.parse_args()
    with wave.open(args.wav, "rb") as audio:
        if audio.getparams()[:3] != (2, 2, 48000):
            parser.error("expected stereo PCM16 at 48 kHz")
        n = audio.getnframes()
        if not 60 * 48000 <= n <= 600 * 48000:
            parser.error("expected a complete recording of 60 to 600 seconds")
        pcm = audio.readframes(n)
        if len(pcm) != n * 4:
            parser.error("truncated WAV")
    envelope = onset_envelope(pcm)
    result = {}
    for rate in args.millibpm:
        result[rate] = [dict(**asdict(part), passes=part.passes)
                        for part in periodicity(envelope, rate)]
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
