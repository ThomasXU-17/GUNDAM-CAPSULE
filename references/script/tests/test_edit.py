"""Exercise real rebuilds against a tiny isolated library, never the working data."""

import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from references.script import ReferenceDB
from references.script.core.database import FILES, TABLES, build
from references.script.manage.edit import add_report, annotate, register


def seed(root):
    rows = {
        "parts": {"number": "Armor_26", "label": "test"},
        "geometries": {"id": "G1", "name": "test"},
        "instances": {
            "id": "I1",
            "number": "Armor_26",
            "geometry": "G1",
            "label": "test",
            "modes": "Armor",
        },
    }
    for table, (name, _) in FILES.items():
        path = root / f"{name}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows[table]) + "\n" if table in rows else "", encoding="utf-8")
    headers = {
        "steps": "step,parts,mode,label,pages",
        "states": "step,from_steps,original",
        "actions": "step",
        "frames": "source,frame_0based,card,topic,related_steps,file",
        "details": "file,action,state,view",
    }
    for table, name in TABLES.items():
        path = root / f"{name}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(headers.get(table, "id") + "\n", encoding="utf-8")
    build(root)


class Edits(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name) / "data"
        seed(self.data)
        self.image = self.data.parent / "来图.png"
        self.image.write_bytes(
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
            )
        )

    def snapshot(self):
        return {f.relative_to(self.data): f.read_bytes() for f in self.data.rglob("*") if f.is_file()}

    def test_register(self):
        photo = register(self.data, self.image, source="其他拍摄")
        self.assertEqual((photo["kind"], photo["width"], photo["height"]), ("photo", 1, 1))
        self.assertEqual((self.data / photo["path"]).read_bytes(), self.image.read_bytes())
        review = json.loads((self.data / "observations/reviews.jsonl").read_text(encoding="utf-8"))
        self.assertEqual((review["media_id"], review["review_status"]), (photo["id"], "unreviewed"))
        with ReferenceDB(self.data) as db:
            self.assertEqual(db.images(review_status="unreviewed")[0]["id"], photo["id"])
        before = self.snapshot()
        for kw in (dict(source="V1", frame=0), dict(source="../V1", frame=1), dict(source="V3", width=5)):
            with self.assertRaises(ValueError):
                register(self.data, self.image, **kw)
            self.assertEqual(self.snapshot(), before)

    def test_observation_history_and_rollback(self):
        frame = register(self.data, self.image, source="v2", frame=0)
        self.assertEqual(frame["id"], "VID-V2-000000")
        initial = annotate(
            self.data,
            dict(
                number="Armor_26",
                instance="I1",
                media_id=frame["id"],
                status="uncertain",
                evidence="像素不足",
            ),
        )
        self.assertEqual((initial["level"], initial["geometry"]), ("instance", "G1"))
        before = self.snapshot()
        with self.assertRaises(ValueError):
            annotate(self.data, initial)
        corrected = dict(initial, status="partial", x=0, y=0, width=1, height=1, evidence="边界可辨")
        with self.assertRaises(ValueError):
            annotate(self.data, dict(corrected, x=1), replace=True)
        self.assertEqual(before, self.snapshot())
        annotate(self.data, corrected, replace=True)
        (path,) = (self.data / "archive/edits").glob("*.json")
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual((saved["before"], saved["after"]), (initial, corrected))
        self.assertEqual(
            json.loads((self.data / "observations/visibility.jsonl").read_bytes()), corrected
        )
        with ReferenceDB(self.data) as db:
            self.assertEqual(db.images("Armor_26")[0]["id"], frame["id"])
            self.assertEqual(db.regions(frame["id"])[0]["status"], "partial")

    def test_report(self):
        source = self.data.parent / "report.md"
        source.write_bytes("# 原稿\r\n".encode())
        record = dict(id="P01", number="Armor_26", role="independent", status="submitted")
        report = add_report(self.data, record, source)
        before = self.snapshot()
        source.write_bytes(b"# other")
        for fields in ({}, {"id": "../P03"}, {"path": "../other"}, {"id": "P02", "number": "Frame_25"}):
            with self.assertRaises(ValueError):
                add_report(self.data, {**record, **fields}, source)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((self.data / report["path"]).read_bytes(), "# 原稿\r\n".encode())
        with ReferenceDB(self.data) as db:
            self.assertEqual(db.research("Armor_26", read=True)[0]["content"].strip(), "# 原稿")

    def test_rebuild_failure(self):
        before = self.snapshot()
        with patch("references.script.manage.edit.build", side_effect=OSError("read only")):
            with self.assertRaises(OSError):
                register(self.data, self.image, source="V3", frame=6)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
