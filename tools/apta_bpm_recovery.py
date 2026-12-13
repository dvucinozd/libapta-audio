# SPDX-License-Identifier: Apache-2.0
"""S360 opt-in host adapter for the traced S341 wav-audit executable.

Inputs must be complete 48 kHz stereo PCM16 WAVs. Only a verified
quarter-stage abstention can trigger additional analysis. No labels.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
import wave


def _run(*args):
    return subprocess.run(args, text=True, capture_output=True, check=True, timeout=90)


def _section(output, frames):
    last = output.splitlines()[-1]
    if last == "abstained":
        return "missing"
    if not last.startswith("result="):
        raise ValueError("unexpected analysis output")
    n, rate, bpm, meter, count = map(int, last[7:].split())
    if (n, rate) != (frames, 48000) or count != output.count("\nbeat="):
        raise ValueError("section does not match expected geometry")
    if count < 0 or not 4000 <= bpm <= 30000 or (not count and meter):
        raise ValueError("invalid delivery")
    return f"grid:{bpm}" if count else f"bpm:{bpm}"


def recover(output, trace, frames, analyze, probe):
    """analyze(start, stop) uses half-open frame bounds on the same input."""
    if _section(output, frames) != "missing" or not 2880000 <= frames <= 28800000:
        return output
    status = {"reject=725": "edge", "reject=730": "energy"}.get(trace[-1] if trace else "")
    if status is None:
        return output
    rates = re.findall(r"^tempo=(\d+) harmonic=(true|false)$", "\n".join(trace), re.M)
    if [flag for _, flag in rates] != ["false", "true"]:
        return output
    parts = []
    for i in range(3):
        start, stop = frames * i // 3, frames * (i + 1) // 3
        parts.append(_section(analyze(start, stop), stop - start))
    decision = _run(probe, status, str(frames), rates[0][0], rates[1][0], *parts).stdout.strip()
    if decision == "keep":
        return output
    if not re.fullmatch(r"bpm=\d+", decision):
        raise ValueError("unexpected recovery decision")
    bpm = int(decision[4:])
    if not 4000 <= bpm <= 30000:
        raise ValueError("invalid tempo")
    # Empty beat list uses the S341 FNV-1a offset basis.
    return (output.splitlines()[0] + "\nhash=2166136261\n"
            f"result={frames}\t48000\t{bpm}\t0\t0\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    parser.add_argument("--control", required=True, type=Path)
    parser.add_argument("--probe", required=True, type=Path)
    args = parser.parse_args()
    control = args.control.resolve()
    with wave.open(str(args.wav), "rb") as audio, tempfile.TemporaryDirectory() as tmp:
        if audio.getparams()[:3] != (2, 2, 48000):
            parser.error("expected stereo PCM16 at 48 kHz")
        baseline = _run(control, args.wav.resolve())

        def analyze(start, stop):
            audio.setpos(start)
            path = Path(tmp) / "part.wav"
            with wave.open(str(path), "wb") as part:
                part.setparams(audio.getparams())
                part.writeframes(audio.readframes(stop - start))
            return _run(control, path).stdout

        print(recover(baseline.stdout, baseline.stderr.splitlines(),
                      audio.getnframes(), analyze, args.probe.resolve()), end="")


if __name__ == "__main__":
    main()
