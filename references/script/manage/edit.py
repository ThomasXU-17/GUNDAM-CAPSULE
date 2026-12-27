"""Small, validated additions to the reference library. No SQL edits."""

import hashlib
import json
import re
import tempfile
from contextlib import contextmanager, suppress
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from ..core.database import FILES, build
from ..query.api import ReferenceDB


def _local(root, name):
    path = root / name
    if not path.is_relative_to(root) or ".." in path.parts or path.resolve() != path:
        raise ValueError(f"资料路径越界或使用重定向 {name}")
    return path


def _line(record):
    return (
        json.dumps(record, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
    ).encode()


def _atomic_write(path, content):
    with tempfile.NamedTemporaryFile(delete=False, dir=path.parent) as handle:
        tmp = Path(handle.name)
    try:
        tmp.write_bytes(content)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


class _Edit:
    def __init__(self, root):
        self.root = root
        self.changes = {}

    def new_file(self, name, raw):
        self.changes[_local(self.root, name)] = (None, raw)

    def rows(self, table):
        path = _local(self.root, FILES[table][0] + ".jsonl")
        return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").split("\n") if line]

    def append_rows(self, table, records):
        path = _local(self.root, FILES[table][0] + ".jsonl")
        old = path.read_bytes()
        separator = b"\n" if old and not old.endswith(b"\n") else b""
        self.changes[path] = (old, old + separator + b"".join(map(_line, records)))

    def write_row(self, table, record, *, replace=False):
        if not replace:
            return self.append_rows(table, [record])
        path = _local(self.root, FILES[table][0] + ".jsonl")
        old = path.read_bytes()
        field = "media_id" if table == "reviews" else "id"
        lines = old.splitlines(keepends=True)
        for i, line in enumerate(lines):
            prior = json.loads(line)
            if prior[field] == record[field]:
                when = datetime.now(timezone.utc)
                history = {"utc": when.isoformat(), "table": table, "before": prior, "after": record}
                name = f"archive/edits/{when:%Y%m%dT%H%M%S%fZ}-{uuid4().hex[:8]}.json"
                self.new_file(name, _line(history))
                lines[i] = _line(record)
                self.changes[path] = (old, b"".join(lines))
                return
        raise ValueError(f"找不到要替换的记录 {record[field]}")

    def commit(self):
        applied = []
        created = []
        try:
            for path, (old, new) in self.changes.items():
                if old is None:
                    parent = self.root
                    for part in path.parent.relative_to(self.root).parts:
                        parent /= part
                        if not parent.exists():
                            parent.mkdir()
                            created.append(parent)
                    with path.open("xb") as out:
                        applied.append((path, old))
                        out.write(new)
                else:
                    if path.read_bytes() != old:
                        raise ValueError(f"资料已变化，请重试 {path.name}")
                    _atomic_write(path, new)
                    applied.append((path, old))
            # build validates the entire library and only then swaps the SQLite file.
            build(self.root)
        except BaseException:
            for path, old in reversed(applied):
                if old is None:
                    path.unlink(missing_ok=True)
                else:
                    _atomic_write(path, old)
            for folder in reversed(created):
                with suppress(OSError):
                    folder.rmdir()  # Only empty directories created by this operation.
            raise


@contextmanager
def _editing(data):
    root = Path(data).resolve(strict=True)
    lock = _local(root, "generated/edit.lock")
    lock.parent.mkdir(exist_ok=True)
    lock.touch(exist_ok=False)
    try:
        edit = _Edit(root)
        yield edit
        edit.commit()
    finally:
        lock.unlink(missing_ok=True)


def _dimensions(raw, ext):
    """Encoded pixel grid, before any display-time orientation transform."""

    def little(offset, size):
        return int.from_bytes(raw[offset : offset + size], "little")

    if ext == ".png" and raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") and len(raw) >= 33:
        return int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big")
    if ext == ".webp" and len(raw) >= 30 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        if raw[12:16] == b"VP8X":
            return little(24, 3) + 1, little(27, 3) + 1
        if raw[12:16] == b"VP8L" and raw[20] == 0x2F:
            return (little(21, 4) & 16383) + 1, ((little(21, 4) >> 14) & 16383) + 1
        if raw[12:16] == b"VP8 " and raw[23:26] == b"\x9d\x01\x2a":
            return little(26, 2) & 16383, little(28, 2) & 16383
    if ext in (".jpg", ".jpeg") and raw.startswith(b"\xff\xd8"):
        i = 2
        while i + 9 <= len(raw) and raw[i] == 255:
            marker = raw[i + 1]
            if marker == 255:
                i += 1
                continue
            size = int.from_bytes(raw[i + 2 : i + 4], "big")
            if size < 2 or i + 2 + size > len(raw) or marker in (0xDA, 0xD9):
                break
            if size >= 7 and 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(raw[i + 7 : i + 9], "big"), int.from_bytes(
                    raw[i + 5 : i + 7], "big"
                )
            i += 2 + size
    raise ValueError("无法识别原图尺寸，请提供 PNG、JPEG 或 WebP 原图")


def register(data, file, *, source, frame=None, width=None, height=None):
    """Register one photograph or zero-based video frame, initially unreviewed."""
    file = Path(file)
    source = source.strip()
    if not source or not file.is_file():
        raise ValueError("需要原图文件及来源")
    raw = file.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    ext = file.suffix.lower()
    w, h = _dimensions(raw, ext)
    if not w or not h or width not in (None, w) or height not in (None, h):
        raise ValueError(f"原图尺寸不符，检测到 {w}×{h}")
    if frame is None:
        key, kind, folder = "PHOTO-" + digest[:20], "photo", "originals/photos"
    else:
        if type(frame) is not int or not 0 <= frame < 2**63 or not re.fullmatch(r"[\w-]{1,64}", source):
            raise ValueError("帧号须为非负整数，视频来源只能含文字、数字、下划线和短横线")
        source = source.upper()
        key, kind, folder = f"VID-{source}-{frame:06d}", "frame", "originals/videos/supplement"
    row = dict(
        id=key,
        kind=kind,
        path=f"{folder}/{key}{ext}",
        sha256=digest,
        source=source,
        frame=frame,
        width=w,
        height=h,
    )
    with _editing(data) as edit:
        for item in edit.rows("media"):
            if item["sha256"] == digest:
                raise ValueError(f"原图内容已登记 {item['id']}")
            if item["id"] == key or (
                frame is not None and (item["source"], item.get("frame")) == (source, frame)
            ):
                raise ValueError(f"原图编号或帧已存在 {item['id']}")
        edit.new_file(row["path"], raw)
        edit.write_row("media", row)
        edit.write_row("reviews", dict(media_id=key, review_status="unreviewed", origin="register"))
    return row


def _require(record, *keys):
    for key in keys:
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"请填写 {key}")


def mark_reviewed(data, image, scan):
    """Record a whole-frame review, separately from individual annotations."""
    _require({"scan": scan}, "scan")
    with _editing(data) as edit:
        with ReferenceDB(edit.root) as db:
            media = db.image(str(image))
        if media["kind"] not in ("photo", "frame"):
            raise ValueError("整图核验只适用于照片或实拍帧")
        row = dict(media_id=media["id"], review_status="reviewed", scan=scan.strip(), origin="manual")
        edit.write_row("reviews", row, replace=True)
    return row


def annotate(data, record, *, replace=False):
    """Append one observation or explicitly revise an existing ID, with history."""
    if not isinstance(record, dict):
        raise ValueError("标注必须是一个 JSON 对象")
    row = dict(record)
    if not replace:
        row.setdefault("id", "OBS-" + uuid4().hex)
    row.setdefault("origin", "manual")
    _require(row, "id", "media_id", "number", "status", "evidence", "origin")
    if any(row.get(k) is not None and type(row[k]) is not int for k in ("x", "y", "width", "height")):
        raise ValueError("原图像素坐标须为整数")
    with _editing(data) as edit:
        if row.get("instance") and not row.get("geometry"):
            by_id = {r["id"]: r["geometry"] for r in edit.rows("instances")}
            row["geometry"] = by_id.get(row["instance"])
        row.setdefault(
            "level",
            "instance" if row.get("instance") else "geometry" if row.get("geometry") else "number",
        )
        edit.write_row("regions", row, replace=replace)
    return row


def add_report(data, record, file):
    """Attach a new UTF-8 Markdown report without modifying any archived report."""
    if not isinstance(record, dict):
        raise ValueError("研究记录必须是一个 JSON 对象")
    row = dict(record)
    row.setdefault("id", "RPT-" + uuid4().hex)
    _require(row, "id", "number", "role", "status")
    if "path" in row or "sha256" in row or not re.fullmatch(r"[\w-]{1,100}", row["id"]):
        raise ValueError("请使用简单报告编号，文件路径和校验值由系统生成")
    if not re.fullmatch(r"[A-Za-z]+_[0-9]+", row["number"]):
        raise ValueError("原册编号无效")
    file = Path(file)
    if file.suffix.lower() != ".md" or not file.is_file():
        raise ValueError("请提供 Markdown 报告文件")
    raw = file.read_bytes()
    if not raw.decode("utf-8-sig").strip():
        raise ValueError("报告为空")
    row["path"] = f"research/reports/{row['number']}/{row['id']}.md"
    row["sha256"] = hashlib.sha256(raw).hexdigest()
    with _editing(data) as edit:
        if any(item["id"] == row["id"] for item in edit.rows("research")):
            raise ValueError(f"报告已存在 {row['id']}")
        edit.new_file(row["path"], raw)
        edit.write_row("research", row)
    return row
