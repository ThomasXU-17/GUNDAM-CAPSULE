"""Regression tests for independent reading packets. No writes to source data."""

import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from references.script.export.package import export_blind


def _manifest(result):
    return json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))


class ArchivedPacket(unittest.TestCase):
    def test_armor_26_original_sequence(self):
        from references.script import ReferenceDB

        with tempfile.TemporaryDirectory() as tmp, ReferenceDB() as db:
            folder = Path(tmp) / "packet"
            expected = db.rows("""
                SELECT b.sha256,m.kind,m.path,b.media_id FROM batches b JOIN media m ON b.media_id=m.id
                WHERE b.number='Armor_26' AND b.batch='B001' ORDER BY b.position
            """)
            self.assertEqual([r["kind"] for r in expected], ["manual"] * 9 + ["frame"] * 29)
            # Check the signed sequence even in the public metadata-only distribution.
            hashes = [r["sha256"] for r in expected]
            self.assertEqual(
                hashlib.sha256("\n".join(hashes).encode("ascii")).hexdigest(),
                "b575491eb8a40633a006e3489691278d22faf2dda9e29f0605d94a170c7ae79f",
            )
            if any(r["media_id"] in db.external_frames and not (db.data / r["path"]).is_file() for r in expected):
                with self.assertRaisesRegex(ValueError, "公开版不含实拍帧"):
                    export_blind(db, "Armor_26", batch="B001", output=folder)
                self.assertFalse(folder.exists())
                manuals = [r["media_id"] for r in expected if r["kind"] == "manual"]
                self.assertEqual(export_blind(db, "Armor_26", ids=manuals, output=folder)["count"], 9)
                return
            result = export_blind(db, "Armor_26", batch="B001", output=folder)
            self.assertEqual(result["count"], 38)
            self.assertEqual({p.name for p in folder.iterdir()}, {"images", "Task.md", "manifest.json"})
            items = _manifest(result)["items"]
            self.assertEqual([r["position"] for r in items], list(range(1, 39)))
            self.assertEqual([r["kind"] for r in items], ["manual"] * 9 + ["frame"] * 29)
            self.assertEqual(
                hashes, [hashlib.sha256((folder / r["file"]).read_bytes()).hexdigest() for r in items]
            )
            self.assertEqual(hashes, [r["sha256"] for r in items])
            with self.assertRaises(FileExistsError):
                export_blind(db, "Armor_26", batch="B001", output=folder)


class PacketSafety(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        self.addCleanup(conn.close)
        conn.executescript("""
            CREATE TABLE media(id TEXT PRIMARY KEY, kind, path, sha256, source, frame,
                               start_page, end_page, caption);
            CREATE TABLE batches(number, batch, position, media_id, sha256);
        """)
        for i, kind in enumerate(("frame", "frame", "photo", "pdf")):
            name = f"private-{i}.jpg" if kind != "pdf" else "private.pdf"
            data = bytes([i])
            (root / name).write_bytes(data)
            conn.execute(
                "INSERT INTO media VALUES (?,?,?,?,?,?,NULL,NULL,?)",
                (
                    str(i),
                    kind,
                    name,
                    hashlib.sha256(data).hexdigest(),
                    "V1",
                    i if kind == "frame" else None,
                    "private caption",
                ),
            )
        self.db = SimpleNamespace(
            data=root,
            conn=conn,
            part=lambda **kw: kw,
            manuals=lambda **kw: [],
            images=lambda **kw: [{"id": "1"}, {"id": "0"}] if kw.get("related") else [{"id": "1"}],
        )

    def test_neutral_selection_and_output(self):
        for selection, expected in [
            ({}, ["0", "1"]),
            ({"ids": ["2", "0"]}, ["2", "0"]),
            ({"all_media": True}, ["0", "1", "2"]),
        ]:
            result = export_blind(self.db, "Armor_26", **selection)
            folder = Path(result["output"])
            self.assertEqual(folder.parent, self.db.data / "generated" / "exports")
            self.assertEqual([r["id"] for r in _manifest(result)["items"]], expected)
            for name in ("Task.md", "manifest.json"):
                self.assertNotIn("private", (folder / name).read_text(encoding="utf-8"))

    def test_invalid_selection(self):
        for selection in (
            {"ids": []},
            {"ids": ["3"]},
            {"ids": ["unknown"]},
            {"ids": ["1"], "all_media": True},
            {"batch": "../B001"},
            {"batch": "B999"},
            {"output": self.db.data / ".." / "escaped"},
        ):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                export_blind(self.db, "Armor_26", **selection)

    def test_refuse_changed_or_external_sources_without_partial_packet(self):
        folder = self.db.data / "out"
        conn = self.db.conn
        conn.execute("INSERT INTO batches VALUES ('Armor_26', 'B002', 1, '0', 'mismatch')")
        with self.assertRaises(ValueError):
            export_blind(self.db, "Armor_26", batch="B002", output=folder)
        for clause in ("path = '../private-1.jpg'", "path = 'private-1.jpg', sha256 = 'bad'"):
            conn.execute("UPDATE media SET " + clause + " WHERE id = '1'")
            with self.assertRaises(ValueError):
                export_blind(self.db, "Armor_26", output=folder)
            self.assertFalse(folder.exists())


if __name__ == "__main__":
    unittest.main()
