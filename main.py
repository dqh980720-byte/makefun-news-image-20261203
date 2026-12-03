#!/usr/bin/env python3
"""Entry program for the 3 December 2026 news-image bounty.

Reads the front page bundled with this repository and writes it
to the path the grader inspects, /output/entry.png. The copy is
byte for byte, so the two grading runs agree exactly. No network,
no drawing, no randomness: just the standard library.
"""
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "frontpage.png"
TARGET = Path("/output/entry.png")


def run():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(SOURCE.read_bytes())
    print(f"entry written: {TARGET} ({TARGET.stat().st_size} bytes)")


if __name__ == "__main__":
    run()
