#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Finds where each camera file starts in a clean sound recording of the same concert.

  uv run multicam_offset.py mix.wav camera1.mp4 camera2.mp4

Several 40-second pieces of the camera sound are searched in the whole recording. The offsets of one file must agree:
a slow drift means different clocks, a jump means a paused camera. Needs ffmpeg.
"""
import argparse
import subprocess
import sys

import numpy as np
from scipy import fft

RATE = 8000


def load(path):
    done = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vn", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True)
    if done.returncode or not done.stdout:
        sys.exit(f"{path}: {done.stderr.decode(errors='replace').strip() or 'no sound'}")
    return np.frombuffer(done.stdout, np.int16).astype(np.float32)


def offsets(mix, camera, piece=40):
    """Yields (time in the camera file, offset, match 0..1, best match elsewhere)."""
    width = min(piece * RATE, len(camera) // 2, len(mix) // 2)
    size = fft.next_fast_len(len(mix) + width, real=True)
    spectrum = fft.rfft(mix, size)
    energy = np.concatenate([[0], np.cumsum(mix.astype(np.float64) ** 2)])
    count = int(np.clip(len(camera) / RATE / 180, 3, 12))
    for start in np.linspace(0, len(camera) - width, count).astype(int):
        part = camera[start:start + width] - camera[start:start + width].mean()
        match = fft.irfft(spectrum * np.conj(fft.rfft(part, size)), size)[:len(mix) - width + 1]
        match = np.abs(match / (np.sqrt(energy[width:] - energy[:-width] + 1e6) * (np.linalg.norm(part) + 1e-6)))
        best = int(match.argmax())
        peak = float(match[best])
        match[max(0, best - RATE):best + RATE] = 0
        yield start / RATE, (best - start) / RATE, peak, float(match.max())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mix")
    parser.add_argument("camera", nargs="+")
    args = parser.parse_args()
    mix = load(args.mix)
    for path in args.camera:
        rows = list(offsets(mix, load(path)))
        good = [offset for _, offset, peak, second in rows if peak > 1.5 * second]
        print(path)
        for at, offset, peak, second in rows:
            print(f"  camera {at:8.1f} s   offset {offset:+10.3f} s   match {peak:.2f}, next best {second:.2f}")
        print(f"  => starts at {np.median(good):+.3f} s of the recording, spread {max(good) - min(good):.3f} s" if good else "  => no reliable match")


if __name__ == "__main__":
    main()
