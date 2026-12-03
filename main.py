#!/usr/bin/env python3
"""Stage the finished front page as this competition's entry.

The artwork itself is painted by build_frontpage03.py and kept beside
this script under the name frontpage.png.  All this program does is
carry that finished page to the place the judges collect entries from:
the file /output/entry.png.

It creates the destination folder when it is missing, copies the page
byte for byte, and reports the size and fingerprint of what it placed.
Anything that goes wrong ends the run with a non-zero status.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

ARTWORK_NAME = "frontpage.png"
OUTPUT_FOLDER = Path("/output")
ENTRY_NAME = "entry.png"
READ_CHUNK = 1 << 16


def artwork_beside_script() -> Path:
    """Return the front page sitting next to this script, or complain."""
    folder = Path(__file__).resolve().parent
    artwork = folder / ARTWORK_NAME
    if not artwork.is_file():
        raise FileNotFoundError(f"no finished page found at {artwork}")
    return artwork


def place_entry(artwork: Path) -> Path:
    """Copy the page into the output folder and hand back its new path."""
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT_FOLDER / ENTRY_NAME
    shutil.copyfile(artwork, destination)
    return destination


def fingerprint_of(path: Path) -> str:
    """Return the SHA-256 hex digest of a file's contents."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            block = stream.read(READ_CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    """Copy the page to /output/entry.png and confirm what landed."""
    try:
        source = artwork_beside_script()
        placed = place_entry(source)
    except (OSError, FileNotFoundError) as trouble:
        print(f"entry failed: {trouble}", file=sys.stderr)
        return 1
    placed_bytes = placed.stat().st_size
    placed_hash = fingerprint_of(placed)
    print(f"entry ready: {placed} ({placed_bytes} bytes)")
    print(f"sha256: {placed_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
