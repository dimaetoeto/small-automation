#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Prints the loudness of a long recording, one row per minute, one number per 5 seconds.

  uv run loudness_map.py concert.wav

Songs, applause and pauses are visible at a glance, which helps to cut a concert into parts. Needs ffmpeg.
"""
import subprocess
import sys

import numpy as np

RATE = 8000


def levels(samples):
    seconds = len(samples) // RATE
    power = (samples[:seconds * RATE].reshape(seconds, RATE).astype(np.float64) / 32768) ** 2
    return 10 * np.log10(power.mean(1) + 1e-10)


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    done = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True)
    if done.returncode:
        sys.exit(done.stderr.decode(errors="replace").strip())
    db = levels(np.frombuffer(done.stdout, np.int16))
    for minute in range(0, len(db), 60):
        row = db[minute:minute + 60]
        print(f"{minute // 60:3d} min " + " ".join(f"{row[i:i + 5].mean():4.0f}" for i in range(0, len(row), 5)))


if __name__ == "__main__":
    main()
