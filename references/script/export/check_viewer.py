"""Check the offline viewer and optional saved / public copies against the reference database."""

import argparse
import base64
import json
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from references.script import ReferenceDB
from references.script.core.database import safe_file


PHOTO_TAG = re.compile(rb"""<script\b[^>]*\sid\s*=\s*["']referencePhotos["'][^>]*>""")
MIME = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
FIELDS = ("width", "height", "source", "author", "timecode", "frame")


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"实拍数据重复键 {key}")
        obj[key] = value
    return obj


def photos(html, name, *, public=False):
    tags = list(PHOTO_TAG.finditer(html))
    if not tags and public:
        return None
    if len(tags) != 1 or b"application/json" not in tags[0][0]:
        raise ValueError(f"{name} 需要唯一的 referencePhotos JSON 区块")
    start = tags[0].end()
    end = html.find(b"</script>", start)
    if end == -1:
        raise ValueError(f"{name} 的实拍区块未结束")
    raw = html[start:end].strip()
    if not raw and public:
        return None
    return json.loads(raw, object_pairs_hook=unique_keys)


def expected(db):
    # Query the individual observations independently of the viewer exporter's part queries.
    groups = defaultdict(dict)
    for row in db.rows(
        """SELECT r.geometry, r.media_id, r.x, r.y, r.width, r.height
           FROM regions r JOIN reviews v USING (media_id) JOIN media m ON m.id=r.media_id
           WHERE m.kind IN ('frame','photo') AND v.review_status='reviewed'
             AND r.status IN ('full','partial') AND r.geometry IS NOT NULL"""
    ):
        boxes = groups[row["geometry"]].setdefault(row["media_id"], [])
        boxes.append([row[k] for k in ("x", "y", "width", "height")])
    return groups


def same_keys(label, actual, wanted):
    if actual != wanted:
        missing = sorted(wanted - actual)
        extra = sorted(actual - wanted)
        raise ValueError(f"{label} 缺少 {missing}，多出 {extra}")


def check_groups(index, groups, masters):
    if not isinstance(index, dict):
        raise ValueError("缺少按母件查询的实拍索引")
    if unknown := set(index) - masters:
        raise ValueError(f"未知母件 {sorted(unknown)}")
    for key in sorted(masters):
        entries = index.get(key, [])
        if not isinstance(entries, list):
            raise ValueError(f"{key} 实拍列表格式错误")
        wanted = groups.get(key, {})
        seen = set()
        for hit in entries:
            if not isinstance(hit, dict) or set(hit) != {"id", "boxes"}:
                raise ValueError(f"{key} 实拍条目格式错误")
            mid, boxes = hit["id"], hit["boxes"]
            if mid in seen or mid not in wanted:
                raise ValueError(f"{key} 重复或无可见证据的实拍 {mid}")
            seen.add(mid)
            if not isinstance(boxes, list) or any(
                not isinstance(box, list) or len(box) != 4 or any(type(n) is not int for n in box)
                for box in boxes
            ) or sorted(boxes) != sorted(wanted[mid]):
                raise ValueError(f"{key} {mid} 定位框与可见性记录不一致")
        same_keys(key, seen, set(wanted))


def check(args):
    with ReferenceDB() as db:
        db.check()
        groups = expected(db)
        masters = {row["id"] for row in db.rows("SELECT id FROM geometries")}
        media = db.rows("SELECT * FROM media WHERE kind IN ('frame','photo')")
        data = db.data

    local = photos(args.html.read_bytes(), args.html.name)
    if not isinstance(local, dict) or set(local) != {"images", "byGeometry"}:
        raise ValueError("实拍数据区块格式错误")
    if not isinstance(local["images"], dict):
        raise ValueError("本地网页缺少实拍原图")
    check_groups(local.get("byGeometry"), groups, masters)
    images = local["images"]
    ids = {mid for group in groups.values() for mid in group}
    same_keys("原图集合", set(images), ids)

    public = args.public.read_bytes() if args.public else None
    if public is not None:
        if b'id="models"' not in public:
            raise ValueError("公开版缺少模型数据区块")
        block = photos(public, args.public.name, public=True)
        if block not in (None, {}, {"images": {}, "byGeometry": {}}):
            raise ValueError("公开版包含实拍数据区块")

    size = 0
    for row in media:
        mid = row["id"]
        if mid not in ids and public is None:
            continue
        path = safe_file(data, row["path"])
        raw = path.read_bytes()
        encoded = base64.b64encode(raw)
        # Also catch originals accidentally packed into other public script blocks.
        if public is not None and encoded in public:
            raise ValueError(f"公开版包含原图 {mid}")
        if mid not in ids:
            continue
        item = images[mid]
        if not isinstance(item, dict) or set(item) != {"src", *FIELDS}:
            raise ValueError(f"{mid} 原图条目字段错误")
        for field in FIELDS:
            if item.get(field) != row[field]:
                raise ValueError(f"{mid} 字段不符 {field}")
        prefix = f"data:image/{MIME[path.suffix.lower()]};base64,"
        if item.get("src") != prefix + encoded.decode("ascii"):
            raise ValueError(f"{mid} 内嵌图片与原始字节或格式不一致")
        size += len(raw)

    if args.saved and photos(args.saved.read_bytes(), args.saved.name) != local:
        raise ValueError("另存网页的实拍数据与本地网页不一致")
    pairs = sum(len(group) for group in groups.values())
    boxes = sum(len(b) for group in groups.values() for b in group.values())
    print(f"通过 · {len(ids)} 张原图（{size:,} 字节） · {len(groups)}/{len(masters)} 款母件有图"
          f" · {pairs} 组母件与原图 · {boxes} 个定位框"
          + (" · 另存副本一致" if args.saved else "") + (" · 公开版无实拍" if args.public else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核对本地网页中的实拍原图、母件索引和定位框")
    parser.add_argument("html", type=Path, help="含实拍的本地独立网页")
    parser.add_argument("--saved", type=Path, help="用“保存网页”生成的副本")
    parser.add_argument("--public", type=Path, help="不含实拍原图的公开网页")
    try:
        check(parser.parse_args())
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError) as exc:
        parser.exit(1, f"实拍校验失败 · {exc}\n")
