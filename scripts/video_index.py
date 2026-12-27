"""Compatibility entry point for the original video command and Python API."""
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from references.script.legacy.video_index import (
    ROOT, VIDEO, MANUALS, PAGE, card_notes, rows, by_file, card_numbers, data, build,
)


if __name__ == "__main__":
    build()
