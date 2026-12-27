"""Build an isolated, reproducible reading packet from original images."""

import hashlib
import json
import re
import tempfile
from pathlib import Path

from ..core.database import safe_path


def _select(db, number, batch, all_media, ids):
    # Explicit allow-list: no captions, annotations, model metadata or reports.
    images = {
        r["id"]: r
        for r in db.conn.execute("""
        SELECT id, kind, path, sha256, source, frame, start_page, end_page
        FROM media WHERE kind IN ('manual', 'frame', 'photo')
        ORDER BY CASE kind WHEN 'manual' THEN 0 WHEN 'frame' THEN 1 ELSE 2 END,
                 source, start_page, frame, id
    """)
    }
    if batch is not None:
        rows = list(
            db.conn.execute(
                """
            SELECT position, media_id, sha256 FROM batches
            WHERE number = ? AND batch = ? ORDER BY position
        """,
                (number, batch),
            )
        )
        selected = []
        for pos, row in enumerate(rows, 1):
            key = row["media_id"]
            if row["position"] != pos or key not in images:
                raise ValueError(f"{number}/{batch} 清单第 {pos} 项缺失或无效")
            if row["sha256"] != images[key]["sha256"]:
                raise ValueError(f"{number}/{batch} 第 {pos} 项与封存哈希不符")
            selected.append(images[key])
        return selected
    if all_media:
        return list(images.values())
    if ids is not None:
        keys = dict.fromkeys([ids] if isinstance(ids, str) else ids)
        if any(k not in images for k in keys):
            raise ValueError("手选清单中含未知 ID 或非原图文件")
        return [images[k] for k in keys]

    wanted = {r["id"] for r in db.manuals(number=number)}
    wanted.update(r["id"] for r in db.images(number=number, visibility=["full", "partial"]))
    wanted.update(r["id"] for r in db.images(number=number, related=True))
    if wanted.difference(images):
        raise ValueError("查询结果中含未登记的原图")
    # Order by source and page/frame, so inclusion reasons cannot be read from order.
    return [r for key, r in images.items() if key in wanted]


def _copy_image(root, folder, row, position):
    path = Path(row["path"])
    if path.anchor or ".." in path.parts:
        raise ValueError(f"原图路径无效 {row['id']}")
    source = (root / path).resolve()
    ext = source.suffix.lower()
    if not source.is_relative_to(root) or ext not in {".jpg", ".jpeg", ".webp", ".png"}:
        raise ValueError(f"原图路径或格式无效 {row['id']}")
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != row["sha256"]:
        raise ValueError(f"原图 SHA-256 不符 {row['id']}")

    # The internal storage path may contain collection names or prior decisions.
    file = f"images/{position:04d}{ext}"
    (folder / file).write_bytes(data)
    item = {"position": position, "file": file, "sha256": digest}
    for field in ("id", "kind", "source", "frame", "start_page", "end_page"):
        if row[field] is not None:
            item[field] = row[field]
    return item


def _task(number, batch, items):
    title = f"{number} / {batch}" if batch else number
    lines = [
        f"# {title} · 独立判读",
        "",
        "仅根据本包中的原图，逐张核实目标件是否可辨。请独立回答以下问题。",
        "",
        "1. 哪些视角能辨认整体轮廓？可见边界、比例和方向有哪些，哪些仍未知？",
        "2. 哪些画面能定位装配形态、相邻件与接合先后？哪些关系只能推断？",
        "",
        "请引用图片序号和图中位置，区分直接观察、推断和未知。另列反例及需要补充的画面。",
        "",
        f"## 原图清单（{len(items)} 张）",
        "",
        "页码对应各分册，视频帧号从 0 起算。文件校验值见 [manifest.json](manifest.json)。",
        "",
    ]
    for item in items:
        label = item["id"]
        if "frame" in item:
            label += f" · {item['source']} 第 {item['frame']} 帧"
        elif "start_page" in item:
            label += f" · {item['source']} 第 {item['start_page']}–{item['end_page']} 页"
        lines.append(f"{item['position']}. [{label}]({item['file']})")
    return "\n".join(lines) + "\n"


def export_blind(db, number, *, batch=None, all_media=False, output=None, ids=None):
    """Export a locked batch, all images, ordered IDs or the default candidate union.

    An explicit output is the new directory itself. No files are merged into an
    existing directory. The default destination is unique on every invocation.
    """
    if sum((batch is not None, all_media, ids is not None)) > 1:
        raise ValueError("批次、全部原图和手选 ID 只能指定一项")
    number = db.part(number=number)["number"]
    if not re.fullmatch(r"[A-Za-z]+_[0-9]+", number):
        raise ValueError("原册编号无效")
    if batch is not None:
        batch = batch.upper()
        if not re.fullmatch(r"B[0-9]{3,}", batch):
            raise ValueError("批次号应为 B001 等格式")
    rows = _select(db, number, batch, all_media, ids)
    if not rows:
        raise ValueError(f"{number} {batch or ''} 无可导出的原图")

    root = Path(db.data).resolve()
    missing = [r["id"] for r in rows if not safe_path(root, r["path"]).is_file()]
    if missing:
        message = f"缺少 {len(missing)} 张原图（{', '.join(missing[:3])}），未导出资料包。"
        if any(key in getattr(db, "external_frames", {}) for key in missing):
            message += "公开版不含实拍帧。请按原图清单补齐并校验，或用 --ids 仅选择已就绪的原图。"
        raise ValueError(message)
    if output is None:
        parent = (root / "generated" / "exports").resolve()
        if not parent.is_relative_to(root):
            raise ValueError("默认导出路径超出数据目录")
    else:
        target = Path(output).expanduser().absolute()
        if ".." in target.parts:
            raise ValueError("导出路径含上级目录跳转")
        parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        if output is None:
            mode = batch or ("all" if all_media else "selected" if ids is not None else "candidates")
            target = parent / f"{number}-{mode}-{Path(tmp).name}"
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"导出目录已存在 {target}")
        folder = Path(tmp) / "packet"
        (folder / "images").mkdir(parents=True)
        items = [_copy_image(root, folder, row, i) for i, row in enumerate(rows, 1)]
        summary = {"number": number, "batch": batch, "count": len(items)}
        manifest = json.dumps({**summary, "items": items}, ensure_ascii=False, indent=2)
        (folder / "manifest.json").write_bytes((manifest + "\n").encode("utf-8"))
        (folder / "Task.md").write_bytes(_task(number, batch, items).encode("utf-8"))
        folder.rename(target)
    return {**summary, "output": str(target), "manifest": str(target / "manifest.json")}
