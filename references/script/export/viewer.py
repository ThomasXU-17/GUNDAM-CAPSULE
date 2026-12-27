"""Emit reviewed, visible originals for the private offline viewer."""

import base64
import json
import sys

from .. import ReferenceDB
from ..core.database import safe_file


def _original(db, item):
    if not item["available"]:
        raise FileNotFoundError(f"本地实拍版需要原图 {item['id']}，请补齐 {item['path']}")
    path = safe_file(db.data, item["path"])
    mime = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}.get(path.suffix.lower())
    if not mime:
        raise ValueError(f"实拍格式不支持 {item['path']}")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    fields = ("width", "height", "source", "author", "timecode", "frame")
    return {
        "src": f"data:image/{mime};base64,{encoded}",
        **{field: item[field] for field in fields},
    }


def viewer_photos(db):
    """Keep each original once and every matching region in original pixels."""
    db.check()
    images = {}
    by_geometry = {}
    for row in db.rows("SELECT id FROM geometries ORDER BY id"):
        geometry = row["id"]
        entries = []
        for kind in ("frame", "photo"):
            entries.extend(
                db.images(
                    geometry=geometry, kind=kind, review_status="reviewed", visibility=["full", "partial"]
                )
            )
        entries.sort(key=lambda r: (r["source"], r["frame"] or 0, r["id"]))
        by_geometry[geometry] = []
        for item in entries:
            key = item["id"]
            if key not in images:
                images[key] = _original(db, item)
            boxes = [[r["x"], r["y"], r["width"], r["height"]] for r in item["matches"]]
            by_geometry[geometry].append({"id": key, "boxes": boxes})
    return {"images": images, "byGeometry": by_geometry}


if __name__ == "__main__":
    with ReferenceDB() as db:
        json.dump(viewer_photos(db), sys.stdout, separators=(",", ":"))
