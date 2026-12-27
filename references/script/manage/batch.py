"""Lock an ordered blind export as a new, replayable research batch."""

import hashlib
import json
import re
from pathlib import Path

from ..core.database import digest
from .edit import _editing, _local


def lock_batch(data, number, batch, manifest):
    """Keep the supplied manifest byte-for-byte and pin its images in order."""
    batch = batch.upper()
    if not re.fullmatch(r"B(?:[0-9]{3}|[1-9][0-9]{3,})", batch) or batch == "B000":
        raise ValueError("请使用从 B001 起的批次号")
    manifest = Path(manifest).resolve(strict=True)
    raw = manifest.read_bytes()
    doc = json.loads(raw)
    if not isinstance(doc, dict) or doc.get("number") != number or doc.get("batch") not in (None, batch):
        raise ValueError("导出清单与指定编号或批次不一致")
    items = doc.get("items")
    if (
        not isinstance(items, list)
        or not items
        or type(doc.get("count")) is not int
        or doc["count"] != len(items)
    ):
        raise ValueError("清单为空或原图数量不符")

    with _editing(data) as edit:
        if not re.fullmatch(r"[A-Za-z]+_[0-9]+", number) or number not in {
            r["number"] for r in edit.rows("parts")
        }:
            raise ValueError("请使用已登记的原册编号")
        if any(r["number"] == number and r["batch"] == batch for r in edit.rows("batches")):
            raise ValueError(f"批次已封存 {number}/{batch}")
        images = {r["id"]: r for r in edit.rows("media") if r["kind"] in ("manual", "frame", "photo")}
        has_files = (manifest.parent / "images").exists()
        rows = []
        seen = set()
        for pos, item in enumerate(items, 1):
            if (
                not isinstance(item, dict)
                or type(item.get("position")) is not int
                or item["position"] != pos
            ):
                raise ValueError(f"清单第 {pos} 项顺序错误")
            key = item.get("id")
            if not isinstance(key, str) or key not in images or key in seen:
                raise ValueError(f"清单第 {pos} 项原图不存在或重复")
            seen.add(key)
            image = images[key]
            fields = ("kind", "source", "frame", "start_page", "end_page", "sha256")
            if any(item.get(f) != image.get(f) for f in fields):
                raise ValueError(f"清单第 {pos} 项来源或哈希不符")
            filename = f"images/{pos:04d}{Path(image['path']).suffix.lower()}"
            if item.get("file") != filename:
                raise ValueError(f"清单第 {pos} 项文件名不符")
            # A detached manifest is sufficient. When present, also check the
            # actual delivery copies. build() verifies all library originals.
            if has_files and digest(_local(manifest.parent, filename)) != image["sha256"]:
                raise ValueError(f"导出原图第 {pos} 项哈希不符")
            rows.append(
                dict(number=number, batch=batch, position=pos, media_id=key, sha256=image["sha256"])
            )

        path = f"research/batches/{number}/{batch}.json"
        edit.new_file(path, raw)
        edit.append_rows("batches", rows)
    return dict(
        number=number, batch=batch, count=len(rows), path=path, sha256=hashlib.sha256(raw).hexdigest()
    )
