"""Compile portable JSONL records and engineering CSV into a disposable SQLite file."""

import csv
import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
# The public checkout may omit exactly this historical set of frame ID/hash pairs.
# This fingerprint never grants exemptions to future imports, manuals or reports.
PUBLIC_INDEX = "originals/public.json"
PUBLIC_FRAMES_SHA256 = "62a3f3eba3d5caced37b4a63a09783b0f6d177a24d94e00405ebe1481abe9730"
# All record-bearing inputs live under data. SQL specifies structure only.
FILES = {
    "media": (
        "originals/manifest",
        """id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('manual','frame','photo','pdf')),
        path TEXT UNIQUE NOT NULL, sha256 TEXT NOT NULL, source TEXT NOT NULL, frame INTEGER,
        start_page INTEGER, end_page INTEGER, width INTEGER, height INTEGER, url TEXT, author TEXT, timecode TEXT,
        UNIQUE(source,frame)""",
    ),
    "parts": ("entities/parts", "number TEXT PRIMARY KEY, label TEXT NOT NULL"),
    "geometries": ("entities/geometries", "id TEXT PRIMARY KEY, name TEXT NOT NULL"),
    "instances": (
        "entities/instances",
        """id TEXT PRIMARY KEY, number TEXT NOT NULL REFERENCES parts,
        geometry TEXT NOT NULL REFERENCES geometries, label TEXT NOT NULL, modes TEXT NOT NULL""",
    ),
    "aliases": (
        "entities/aliases",
        "alias TEXT NOT NULL, number TEXT NOT NULL REFERENCES parts, PRIMARY KEY(alias,number)",
    ),
    "reviews": (
        "observations/reviews",
        """media_id TEXT PRIMARY KEY REFERENCES media, review_status TEXT NOT NULL
        CHECK(review_status IN ('unreviewed','reviewed')), scan TEXT, origin TEXT NOT NULL""",
    ),
    "supplements": (
        "observations/supplements",
        """media_id TEXT PRIMARY KEY REFERENCES media, mechanism TEXT,
        action TEXT, state TEXT, basis TEXT""",
    ),
    "regions": (
        "observations/visibility",
        """id TEXT PRIMARY KEY, media_id TEXT NOT NULL REFERENCES media,
        number TEXT NOT NULL REFERENCES parts, geometry TEXT REFERENCES geometries, instance TEXT REFERENCES instances,
        level TEXT NOT NULL CHECK(level IN ('number','geometry','instance')),
        status TEXT NOT NULL CHECK(status IN ('full','partial','occluded','uncertain')),
        x INTEGER,y INTEGER,width INTEGER,height INTEGER,evidence TEXT NOT NULL,origin TEXT NOT NULL""",
    ),
    "relevance": (
        "relations/relevance",
        """media_id TEXT NOT NULL REFERENCES media,scope TEXT NOT NULL
        CHECK(scope IN ('number','instance')),subject TEXT NOT NULL,relation TEXT NOT NULL,
        via_steps TEXT,via_neighbors TEXT,origin TEXT NOT NULL, PRIMARY KEY(media_id,scope,subject)""",
    ),
    "neighbors": (
        "relations/adjacency",
        """instance TEXT NOT NULL REFERENCES instances,neighbor TEXT NOT NULL,
        basis TEXT NOT NULL,PRIMARY KEY(instance,neighbor)""",
    ),
    "step_links": (
        "relations/steps",
        """instance TEXT NOT NULL REFERENCES instances,step TEXT NOT NULL REFERENCES steps(step),
        PRIMARY KEY(instance,step)""",
    ),
    "manuals": (
        "relations/manuals",
        """number TEXT NOT NULL REFERENCES parts,media_id TEXT NOT NULL REFERENCES media,
        PRIMARY KEY(number,media_id)""",
    ),
    "batches": (
        "research/batches",
        """number TEXT NOT NULL REFERENCES parts,batch TEXT NOT NULL,position INTEGER NOT NULL,
        media_id TEXT NOT NULL REFERENCES media,sha256 TEXT NOT NULL,PRIMARY KEY(number,batch,position)""",
    ),
    "research": (
        "research/records",
        """id TEXT PRIMARY KEY,number TEXT NOT NULL REFERENCES parts,batch TEXT,
        role TEXT NOT NULL,status TEXT NOT NULL,path TEXT NOT NULL,sha256 TEXT NOT NULL,summary TEXT""",
    ),
}
TABLES = {
    "steps": "engineering/assembly/Steps",
    "states": "engineering/logic/States",
    "actions": "engineering/assembly/Actions",
    "interfaces": "engineering/assembly/Interfaces",
    "iterations": "engineering/appearance/Iterations",
    "measurements": "engineering/print/Parts",
    "contacts": "engineering/print/Contacts",
    "frames": "observations/video/Frames",
    "details": "observations/video/Details",
    "retests": "observations/video/Retest",
}
INDEXES = """
CREATE INDEX region_number ON regions(number,status);
CREATE INDEX region_media ON regions(media_id);
CREATE INDEX region_geometry ON regions(geometry);
CREATE INDEX relevance_subject ON relevance(scope,subject);
CREATE INDEX instance_number ON instances(number);
CREATE INDEX related_steps ON step_links(step);
CREATE INDEX related_actions ON actions(step);
CREATE TABLE metadata(fingerprint TEXT NOT NULL);
CREATE TABLE step_media(step TEXT REFERENCES steps(step),media_id TEXT REFERENCES media,PRIMARY KEY(step,media_id));
CREATE TABLE themes(media_id TEXT PRIMARY KEY REFERENCES media,card TEXT,mechanism TEXT,action TEXT,state TEXT,
                    steps TEXT,view TEXT,basis TEXT);
"""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_path(data, path):
    target = (data / path).resolve()
    if Path(path).anchor or ".." in Path(path).parts or not target.is_relative_to(data.resolve()):
        raise ValueError(f"无效资料路径 {path}")
    return target


def safe_file(data, path):
    target = safe_path(data, path)
    if not target.is_file():
        raise ValueError(f"无效资料路径 {path}")
    return target


def external_frames(data):
    """Read the release opt-in, pinned independently of mutable media records."""
    if not (data / PUBLIC_INDEX).exists():
        return {}
    doc = json.loads(safe_file(data, PUBLIC_INDEX).read_bytes())
    frames = doc.get("external_frames") if isinstance(doc, dict) else None
    if not isinstance(frames, dict) or len(frames) != 221:
        raise ValueError("公开版外部媒体清单应包含 221 个既有帧")
    pairs = json.dumps(frames, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(pairs).hexdigest() != PUBLIC_FRAMES_SHA256:
        raise ValueError("公开版外部媒体的编号或哈希与原始清单不符")
    return frames


def fingerprint(data):
    h = hashlib.sha256(Path(__file__).read_bytes())
    if (data / PUBLIC_INDEX).exists():
        h.update(PUBLIC_INDEX.encode())
        h.update(safe_file(data, PUBLIC_INDEX).read_bytes())
    for name in [f"{x}.jsonl" for x, _ in FILES.values()] + [f"{x}.csv" for x in TABLES.values()]:
        h.update(name.encode())
        h.update((data / name).read_bytes())
    return h.hexdigest()


def load_jsonl(conn, data, table, name, definition):
    conn.execute(f'CREATE TABLE "{table}" ({definition}) STRICT')
    fields = [r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')]
    sql = f'INSERT INTO "{table}" VALUES ({",".join("?" for _ in fields)})'
    with (data / (name + ".jsonl")).open(encoding="utf-8-sig") as stream:
        for pos, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
                if not isinstance(row, dict) or row.keys() - set(fields):
                    raise ValueError("字段不在数据定义内")
                conn.execute(sql, [row.get(f) for f in fields])
            except (ValueError, sqlite3.Error) as exc:
                raise ValueError(f"{name}.jsonl 第 {pos} 行 {exc}") from exc


def load_csv(conn, data, table, name):
    with (data / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        names = next(reader)
        columns = ",".join('"' + key.replace('"', '""') + '" TEXT' for key in names)
        conn.execute(f'CREATE TABLE "{table}" ({columns})')
        conn.executemany(f'INSERT INTO "{table}" VALUES ({",".join("?" for _ in names)})', reader)
        if table in ("steps", "states"):
            conn.execute(f"CREATE UNIQUE INDEX {table}_id ON {table}(step)")


def connect_media(conn):
    paths = {Path(p).name: i for i, p in conn.execute("SELECT id,path FROM media WHERE kind='manual'")}
    for step, originals in conn.execute("SELECT step,original FROM states"):
        for name in originals.split():
            conn.execute("INSERT INTO step_media VALUES (?,?)", (step, paths[name]))
    rows = conn.execute("""SELECT f.source,f.frame_0based,f.card,f.topic,d.action,d.state,f.related_steps,d.view
                          FROM frames f JOIN details d ON f.file=d.file""")
    for source, frame, *fields in rows:
        media = conn.execute(
            "SELECT id FROM media WHERE source=? AND frame=?", (source, frame)
        ).fetchone()
        if not media:
            raise ValueError(f"找不到原帧 {source} {frame}")
        conn.execute(
            "INSERT INTO themes VALUES (?,?,?,?,?,?,?,?)", (media[0], *fields, "Frames.csv + Details.csv")
        )
    conn.execute(
        """INSERT INTO themes SELECT media_id,'',mechanism,action,state,'','',basis FROM supplements"""
    )


def audit_migration(data):
    """Compare the current tree to the one-time migration ledger on explicit request."""
    changes = []
    live = 0
    external = 0
    local_only = 0
    frames = set(external_frames(data).values())
    for line in (data / "archive/migration/files.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["action"] == "external_backup":
            external += 1
            continue
        if row["action"] == "local_only":
            if not frames or row["new_path"] is not None or (
                row["old_sha256"] not in frames and row["old_path"] != "references/VideoMechanisms.pdf"
            ):
                raise ValueError(f"此文件不能跳过迁移校验 {row['old_path']}")
            local_only += 1
            continue
        rel = Path(row["new_path"]).relative_to("references/data")
        if digest(safe_file(data, rel)) != row["new_sha256"]:
            changes.append(rel.as_posix())
        live += 1
    if changes:
        raise ValueError(f"与迁移完成时不同的文件 {changes}")
    return {"verified_files": live, "external_backup_only": external, "local_only": local_only}


def verify_batches(conn, data):
    for number, batch in conn.execute("SELECT DISTINCT number,batch FROM batches"):
        directory = Path("research/batches") / number
        path = directory / (batch + ".json")
        expected = [
            tuple(r)
            for r in conn.execute(
                "SELECT position,media_id,sha256 FROM batches WHERE number=? AND batch=? ORDER BY position",
                (number, batch),
            )
        ]
        if (data / path).is_file():
            doc = json.loads(safe_file(data, path).read_bytes())
            actual = [(i["position"], i["id"], i["sha256"]) for i in doc["items"]]
            if (
                doc["number"] != number
                or doc["batch"] not in (None, batch)
                or doc["count"] != len(expected)
                or expected != actual
            ):
                raise ValueError(f"封存清单与批次顺序不同 {path}")
        else:
            # The initial archive was signed as a Markdown table before the JSON format.
            md = safe_file(data, path.with_suffix(".md")).read_text(encoding="utf-8-sig")
            listed = [
                s.rstrip().rstrip("|").strip().split("|")[-1].strip()
                for s in md.splitlines()
                if s.startswith("|") and s.split("|")[1].strip().isdigit()
            ]
            if listed != [row[2] for row in expected]:
                raise ValueError(f"原始交接表与批次顺序不同 {number}/{batch}")


def validate(conn, data, *, hashes=True, pilot=False):
    if conn.execute("PRAGMA quick_check").fetchone()[0] != "ok":
        raise ValueError("SQLite 完整性检查失败")
    checks = {
        "无效外键": "PRAGMA foreign_key_check",
        "重复原图": "SELECT sha256 FROM media GROUP BY sha256 HAVING count(*)>1",
        "重复识别框": """SELECT media_id FROM regions WHERE x IS NOT NULL
            GROUP BY media_id,number,geometry,x,y,width,height HAVING count(*)>1""",
        "空白标注": "SELECT id FROM regions WHERE trim(evidence)=''",
        "重复批次图": "SELECT batch FROM batches GROUP BY number,batch,media_id HAVING count(*)>1",
        "识别层级或坐标不符": """SELECT r.id FROM regions r JOIN media m ON m.id=r.media_id WHERE
          (r.instance IS NOT NULL) != (r.level='instance') OR
          (r.geometry IS NOT NULL) != (r.level!='number') OR
          (r.geometry IS NOT NULL AND NOT EXISTS (SELECT 1 FROM instances i WHERE i.number=r.number
             AND i.geometry=r.geometry AND (r.instance IS NULL OR r.instance=i.id))) OR
          (r.status IN ('full','partial') AND (r.x IS NULL OR r.y IS NULL OR r.width IS NULL OR r.height IS NULL
             OR r.x<0 OR r.y<0 OR r.width<=0 OR r.height<=0 OR m.width IS NULL OR m.height IS NULL
             OR r.x+r.width>m.width OR r.y+r.height>m.height)) OR
          (r.status NOT IN ('full','partial') AND coalesce(r.x,r.y,r.width,r.height) IS NOT NULL)""",
        "关联目标错误": """SELECT subject FROM relevance WHERE
          (scope='number' AND subject NOT IN (SELECT number FROM parts)) OR
          (scope='instance' AND subject NOT IN (SELECT id FROM instances))""",
        "原帧缺少核验状态": "SELECT id FROM media WHERE kind IN ('frame','photo') EXCEPT SELECT media_id FROM reviews",
        "原帧主题缺失": "SELECT file FROM frames EXCEPT SELECT file FROM details",
        "原帧标注孤立": "SELECT file FROM details EXCEPT SELECT file FROM frames",
        "批次哈希不符": "SELECT b.media_id FROM batches b JOIN media m ON b.media_id=m.id WHERE b.sha256!=m.sha256",
        "批次缺项": """SELECT number,batch FROM batches GROUP BY number,batch
                      HAVING min(position)!=1 OR max(position)!=count(*)""",
        "帧号错误": "SELECT id FROM media WHERE kind='frame' AND (frame IS NULL OR frame<0)",
        "缺少步骤状态": "SELECT step FROM steps EXCEPT SELECT step FROM states",
        "说明书关联错误": "SELECT media_id FROM manuals JOIN media ON media_id=id WHERE kind!='manual'",
    }
    if not pilot:
        checks["邻件不存在"] = "SELECT neighbor FROM neighbors EXCEPT SELECT id FROM instances"
        checks["动作步骤不存在"] = "SELECT step FROM actions EXCEPT SELECT step FROM steps"
        all_steps = {r[0] for r in conn.execute("SELECT step FROM steps")}
        all_ids = {r[0] for r in conn.execute("SELECT id FROM instances")}
        for table, field, keys in [
            ("states", "from_steps", all_steps),
            ("steps", "parts", all_ids),
            ("themes", "steps", all_steps),
            ("relevance", "via_steps", all_steps),
            ("relevance", "via_neighbors", all_ids),
        ]:
            for (val,) in conn.execute(f"SELECT DISTINCT {field} FROM {table}"):
                if unknown := set((val or "").split()) - keys:
                    raise ValueError(f"{table}.{field} 无效引用 {unknown}")
    for label, sql in checks.items():
        bad = conn.execute(sql).fetchone()
        if bad:
            raise ValueError(f"{label} {tuple(bad)}")
    verify_batches(conn, data)
    original_files = {
        p.relative_to(data).as_posix()
        for p in (data / "originals").rglob("*")
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".webp", ".png", ".pdf")
    }
    if unlisted := original_files - {p[0] for p in conn.execute("SELECT path FROM media")}:
        raise ValueError(f"原图尚未登记 {sorted(unlisted)}")
    if not pilot and (data / "engineering/logic/Parts.csv").is_file():
        with (data / "engineering/logic/Parts.csv").open(encoding="utf-8-sig", newline="") as stream:
            mapping = {r["part_id"]: r["geometry_id"] for r in csv.DictReader(stream)}
        if mapping != dict(conn.execute("SELECT id,geometry FROM instances")):
            raise ValueError("实体与工程逐件表的母件映射不一致")
        library = data.parent.parent / "manifests/Parts.json"
        if library.is_file():
            model = json.loads(library.read_text(encoding="utf-8-sig"))
            if set(model["meshes"]) != set(mapping.values()) or any(
                model["shared_instances"].get(i, i) != g for i, g in mapping.items()
            ):
                raise ValueError("母件映射与当前 Blender 工程清单不一致")
    external = external_frames(data)
    missing = 0
    pending = set(external)
    for key, kind, path, expected in conn.execute(
        "SELECT id,kind,path,sha256 FROM media UNION ALL SELECT NULL,NULL,path,sha256 FROM research"
    ):
        if key in external:
            if kind != "frame" or expected != external[key]:
                raise ValueError(f"外部媒体与原图登记不符 {key}")
            pending.remove(key)
            target = safe_path(data, path)
            if not target.is_relative_to(data / "originals/videos"):
                raise ValueError(f"外部原帧路径错误 {path}")
            if not target.exists():
                missing += 1
                continue
            # Rehydrated frames get exactly the same integrity checks as local originals.
        full = safe_file(data, path)
        if hashes and digest(full) != expected:
            raise ValueError(f"哈希不符 {path}")
    if pending:
        raise ValueError(f"外部原帧未登记 {sorted(pending)}")
    counts = {
        t: conn.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
        for t in (
            "parts",
            "instances",
            "geometries",
            "media",
            "regions",
            "relevance",
            "steps",
            "actions",
            "batches",
        )
    }
    return dict(counts, external_frames=len(external), missing_external_frames=missing)


def build(data=DATA, *, pilot=False):
    data = Path(data).resolve()
    target = data / "generated/references.sqlite"
    target.parent.mkdir(parents=True, exist_ok=True)
    before = fingerprint(data)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False, suffix=".sqlite") as f:
        tmp = Path(f.name)
    try:
        conn = sqlite3.connect(tmp)
        try:
            conn.execute("PRAGMA foreign_keys=ON")
            for table, name in TABLES.items():
                load_csv(conn, data, table, name)
            for table, (name, definition) in FILES.items():
                load_jsonl(conn, data, table, name, definition)
            conn.executescript(INDEXES)
            connect_media(conn)
            result = validate(conn, data, pilot=pilot)
            if fingerprint(data) != before:
                raise ValueError("构建时数据变化，请重试")
            conn.execute("INSERT INTO metadata VALUES (?)", (before,))
            conn.commit()
        finally:
            conn.close()
        tmp.replace(target)
        return result
    finally:
        tmp.unlink(missing_ok=True)
