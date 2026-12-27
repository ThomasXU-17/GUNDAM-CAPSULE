"""Compatibility entry point for the original video command and Python API."""
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from references.script.legacy.video_query import (
    ROOT, REFS, PREFIX, ROLES, card_notes, read_csv, card_ids, part_ids,
    load, check, matches, query, display, main,
)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
