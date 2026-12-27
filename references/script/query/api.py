"""Shared Python and command-line reference queries. Every path returned is relative to data."""

import os
import sqlite3
from pathlib import Path

from ..core.database import (
    DATA,
    audit_migration,
    build,
    external_frames,
    fingerprint,
    safe_file,
    validate,
)
from ..export.package import export_blind
from .documents import Documents


def marks(items):
    return ",".join("?" for _ in items)


class ReferenceDB(Documents):
    def __init__(self, data=None):
        self.data = Path(data or os.getenv("GUNDAM_REFERENCE_DATA") or DATA).resolve()
        self.external_frames = external_frames(self.data)
        path = self.data / "generated/references.sqlite"
        if not path.exists():
            build(self.data)
        self.conn = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        self.conn.row_factory = sqlite3.Row
        if self.conn.execute("SELECT fingerprint FROM metadata").fetchone()[0] != fingerprint(self.data):
            self.close()
            raise ValueError("源数据或表定义已变化，请运行 ref.py build")

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def rows(self, sql, *args):
        return [dict(r) for r in self.conn.execute(sql, args)]

    def check(self, *, pilot=False, migration=False):
        summary = validate(self.conn, self.data, pilot=pilot)
        if migration:
            summary["migration"] = audit_migration(self.data)
        return summary

    def numbers(self, term):
        term = term.strip()
        exact = self.rows("SELECT number FROM parts WHERE number=? COLLATE NOCASE", term)
        if exact:
            return [exact[0]["number"]]
        hits = self.rows("SELECT number FROM aliases WHERE alias=? COLLATE NOCASE ORDER BY number", term)
        if not hits and term:
            hits = self.rows(
                """SELECT DISTINCT number FROM aliases
                                WHERE instr(lower(alias),lower(?)) ORDER BY number""",
                term,
            )
        return [h["number"] for h in hits]

    def _scope(self, number=None, geometry=None, instance=None):
        if sum(x is not None for x in (number, geometry, instance)) != 1:
            raise ValueError("请指定一个原册编号、母件或实例")
        if number is not None:
            candidates = self.numbers(number)
            if len(candidates) != 1:
                raise ValueError(f"{number} 的候选编号 {candidates}，请指定唯一编号")
            key, val = "number", candidates[0]
        else:
            key, val = ("geometry", geometry) if geometry else ("id", instance)
        items = self.rows(f"SELECT * FROM instances WHERE {key}=? COLLATE NOCASE ORDER BY id", val)
        if not items:
            raise ValueError(f"无此对象 {val}")
        return items[0]["number"], [i["id"] for i in items], items

    def part(self, number=None, *, geometry=None, instance=None):
        n, ids, items = self._scope(number, geometry, instance)
        steps = self.rows(
            f"""SELECT DISTINCT s.step,s.mode,s.label,s.pages FROM steps s JOIN step_links l
            ON l.step=s.step WHERE l.instance IN ({marks(ids)}) ORDER BY s.rowid""",
            *ids,
        )
        return dict(
            number=n,
            label=self.rows("SELECT label FROM parts WHERE number=?", n)[0]["label"],
            instances=items,
            steps=steps,
            visible_frames=len(self.images(number, geometry=geometry, instance=instance)),
            related_frames=len(self.images(number, geometry=geometry, instance=instance, related=True)),
            manuals=[m["id"] for m in self.manuals(number=n)],
            research=self.rows(
                "SELECT role,status,count(*) AS count FROM research WHERE number=? GROUP BY role,status",
                n,
            ),
        )

    def parts(self, *, assembly=None, has_visible_images=None, independent_review=None, text=None):
        hits = set(self.numbers(text)) if text else None
        data = self.rows("""SELECT p.*,
             (SELECT count(DISTINCT media_id) FROM regions WHERE number=p.number AND status IN ('full','partial')) visible_frames,
             (SELECT count(*) FROM research WHERE number=p.number AND role='independent') independent_reports,
             (SELECT group_concat(DISTINCT modes) FROM instances WHERE number=p.number) modes
             FROM parts p ORDER BY number""")
        return [
            r
            for r in data
            if (hits is None or r["number"] in hits)
            and (not assembly or assembly.lower() in r["modes"].lower())
            and (has_visible_images is None or bool(r["visible_frames"]) == has_visible_images)
            and (independent_review is None or bool(r["independent_reports"]) == independent_review)
        ]

    def _availability(self, item):
        item["external"] = item["id"] in self.external_frames
        item["available"] = (self.data / item["path"]).is_file()
        return item

    def _media(self, image):
        key = Path(image).stem
        row = self.rows(
            """SELECT * FROM media WHERE id=? COLLATE NOCASE OR path=? OR
            (kind='frame' AND printf('%s_%05d',source,frame)=? COLLATE NOCASE)""",
            key,
            image,
            key,
        )
        if len(row) != 1:
            raise ValueError(f"原图不存在或不唯一 {image}")
        return self._availability(row[0])

    def regions(self, image):
        return self.rows("SELECT * FROM regions WHERE media_id=? ORDER BY id", self._media(image)["id"])

    def image(self, image):
        item = self._media(image)
        key = item["id"]
        return dict(
            **item,
            regions=self.regions(key),
            review=self.rows("SELECT * FROM reviews WHERE media_id=?", key),
            theme=self.rows("SELECT * FROM themes WHERE media_id=?", key),
            steps=self.rows("SELECT step FROM step_media WHERE media_id=?", key),
            related=self.rows("SELECT * FROM relevance WHERE media_id=?", key),
        )

    def images(
        self,
        number=None,
        *,
        geometry=None,
        instance=None,
        contains=None,
        visibility=None,
        source=None,
        related=False,
        step=None,
        mechanism=None,
        action=None,
        state=None,
        card=None,
        review_status=None,
        origin=None,
        kind=None,
        text=None,
    ):
        """Filter independently per target, then intersect by original. Default part filter is visible."""
        scopes = []
        if any(x is not None for x in (number, geometry, instance)):
            scopes.append((number, geometry, instance))
        if isinstance(contains, str):
            contains = [contains]
        scopes.extend((n, None, None) for n in (contains or ()))
        conditions = ["m.kind!='pdf'"]
        args = []
        if visibility is not None and related:
            raise ValueError("可见性查询和关联查询请分别执行")
        if isinstance(visibility, str):
            visibility = [visibility]
        states = visibility or ("full", "partial")
        if set(states) - {"partial", "full", "occluded", "uncertain"}:
            raise ValueError("无效可见性状态")
        if not scopes and (visibility or origin or related):
            scopes.append((None, None, None))
        # Apply the same predicates to frame selection and the list of citations.
        matches = []
        for n, g, i in scopes:
            ids = []
            if n or g or i:
                num, ids, members = self._scope(n, g, i)
            if related:
                sql = "SELECT * FROM relevance WHERE 1"
                params = []
                if ids:
                    sql += f" AND ((scope='instance' AND subject IN ({marks(ids)}))"
                    params.extend(ids)
                    if n:
                        sql += " OR (scope='number' AND subject=?)"
                        params.append(num)
                    sql += ")"
            else:
                sql = f"SELECT * FROM regions WHERE status IN ({marks(states)})"
                params = list(states)
                if ids:
                    field, val = (
                        ("number", num)
                        if n
                        else (("geometry", members[0]["geometry"]) if g else ("instance", ids[0]))
                    )
                    sql += f" AND {field}=?"
                    params.append(val)
            if origin:
                sql += " AND origin=?"
                params.append(origin)
            conditions.append(f"m.id IN ({sql.replace('SELECT *', 'SELECT media_id')})")
            args.extend(params)
            matches.append((sql, params))
        for field, value in (
            ("m.source", source),
            ("m.kind", kind),
            ("v.review_status", review_status),
            ("t.card", card),
            ("t.state", state),
        ):
            if value:
                conditions.append(f"{field}=? COLLATE NOCASE")
                args.append(value)
        for field, value in (("t.mechanism", mechanism), ("t.action", action)):
            if value:
                conditions.append(f"instr(lower({field}),lower(?))")
                args.append(value)
        if step:
            conditions.append("""(instr(' '||t.steps||' ',' '||?||' ') OR EXISTS(
                SELECT 1 FROM step_media x WHERE x.media_id=m.id AND x.step=?))""")
            args.extend([step.upper()] * 2)
        if text:
            conditions.append("""(instr(lower(coalesce(t.mechanism,'')||coalesce(t.action,'')||coalesce(v.scan,'')),lower(?))
                  OR EXISTS(SELECT 1 FROM regions r WHERE r.media_id=m.id AND instr(lower(r.evidence),lower(?))))""")
            args.extend([text, text])
        result = self.rows(
            """SELECT m.*,v.review_status,t.card,t.state,t.action,t.mechanism,t.steps,t.view
            FROM media m LEFT JOIN reviews v ON v.media_id=m.id LEFT JOIN themes t ON t.media_id=m.id WHERE """
            + " AND ".join(conditions)
            + " ORDER BY m.source,m.frame,m.start_page,m.id",
            *args,
        )
        if matches:
            by_id = {row["id"]: row for row in result}
            for row in result:
                row["matches"] = []
            seen = set()
            for sql, params in matches:
                for match in self.rows(sql + " ORDER BY rowid", *params):
                    key = (
                        (match["media_id"], match["scope"], match["subject"]) if related else match["id"]
                    )
                    if match["media_id"] in by_id and key not in seen:
                        by_id[match["media_id"]]["matches"].append(match)
                        seen.add(key)
        return [self._availability(item) for item in result]

    def manuals(self, number):
        n = self._scope(number)[0]
        return self.rows(
            """SELECT * FROM media WHERE id IN
              (SELECT media_id FROM manuals WHERE number=? UNION
               SELECT sm.media_id FROM step_media sm JOIN step_links sl ON sl.step=sm.step
               JOIN instances i ON sl.instance=i.id WHERE i.number=?)
              ORDER BY source,start_page,id""",
            n,
            n,
        )

    def neighbors(self, number=None, *, instance=None, geometry=None):
        _, ids, _ = self._scope(number, geometry, instance)
        return self.rows(
            f"""SELECT * FROM neighbors WHERE instance IN ({marks(ids)})
                    ORDER BY instance,neighbor""",
            *ids,
        )

    def relation(self, first, second):
        _, a, _ = self._scope(first)
        _, b, _ = self._scope(second)

        def between(table, x, y):
            return self.rows(
                f"""SELECT * FROM {table} WHERE
                ({x} IN ({marks(a)}) AND {y} IN ({marks(b)})) OR
                ({y} IN ({marks(a)}) AND {x} IN ({marks(b)}))""",
                *a,
                *b,
                *a,
                *b,
            )

        return dict(
            neighbors=between("neighbors", "instance", "neighbor"),
            model_interfaces=between("interfaces", "a", "b"),
            model_contacts=between("contacts", "a", "b"),
            common_steps=self.rows(
                f"""SELECT step FROM step_links WHERE instance IN ({marks(a)})
                        INTERSECT SELECT step FROM step_links WHERE instance IN ({marks(b)})""",
                *a,
                *b,
            ),
            visible_together=[m["id"] for m in self.images(contains=[first, second])],
        )

    def dependencies(self, number):
        _, ids, _ = self._scope(number)
        return self.rows(
            f"""SELECT DISTINCT s.step,s.label,s.mode,t.from_steps,t.introduced,t.put_aside
            FROM steps s JOIN states t ON s.step=t.step JOIN step_links l ON s.step=l.step
            WHERE l.instance IN ({marks(ids)}) ORDER BY s.rowid""",
            *ids,
        )

    def step(self, step):
        key = step.upper()
        found = self.rows("SELECT * FROM steps WHERE step=?", key)
        if not found:
            raise ValueError(f"无此步骤 {key}")
        return dict(
            **found[0],
            state=self.rows("SELECT * FROM states WHERE step=?", key)[0],
            manuals=self.rows(
                "SELECT * FROM media WHERE id IN (SELECT media_id FROM step_media WHERE step=?)", key
            ),
            frames=self.images(step=key, kind="frame"),
            actions=self.rows("SELECT * FROM actions WHERE step=?", key),
            interfaces=self.rows("SELECT * FROM interfaces WHERE step=?", key),
        )

    def research(self, number, *, status=None, history=False, read=False):
        n = self._scope(number)[0]
        sql = "SELECT * FROM research WHERE number=?"
        if status:
            result = self.rows(sql + " AND status=?", n, status)
        else:
            result = self.rows(sql + ("" if history else " AND status!='archived'"), n)
        if read:
            for row in result:
                row["content"] = safe_file(self.data, row["path"]).read_text(encoding="utf-8-sig")
        return result

    def engineering(self, number, *, version=None, mode=None):
        _, ids, _ = self._scope(number)

        def find(table, key):
            return self.rows(f"SELECT * FROM {table} WHERE {key} IN ({marks(ids)})", *ids)

        iterations = find("iterations", "part_id")
        if version:
            return {"iterations": [x for x in iterations if x["version"] == version]}
        tables = {"geometry": find("measurements", "id")}
        for table in ("contacts", "interfaces"):
            tables[table] = self.rows(
                f"SELECT * FROM {table} WHERE a IN ({marks(ids)}) OR b IN ({marks(ids)})", *ids, *ids
            )
        if mode:
            return {
                key: [x for x in vals if x["mode"].lower() == mode.lower()]
                for key, vals in tables.items()
            }
        return dict(**tables, iterations=iterations)

    def coverage(self, number=None, *, missing=False):
        parts = self.parts()
        if number:
            n = self._scope(number)[0]
            parts = [r for r in parts if r["number"] == n]
        uncovered = [r["number"] for r in parts if not r["visible_frames"]]
        if missing:
            return uncovered
        rows = self.rows("""SELECT i.geometry,i.number,count(DISTINCT r.media_id) AS frames FROM instances i
            LEFT JOIN regions r ON r.geometry=i.geometry AND r.status IN ('full','partial')
            GROUP BY i.geometry,i.number ORDER BY i.number,i.geometry""")
        if number:
            rows = [r for r in rows if r["number"] == n]
        return dict(
            numbers=len(parts),
            covered=len(parts) - len(uncovered),
            missing=uncovered,
            geometries=len(rows),
            covered_geometries=sum(bool(x["frames"]) for x in rows),
            review_totals=self.rows(
                "SELECT review_status,count(*) AS count FROM reviews GROUP BY review_status"
            ),
            parts=parts,
            by_geometry=rows,
        )

    def export(self, number, **opts):
        return export_blind(self, number, **opts)
