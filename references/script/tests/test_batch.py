"""Round-trip a temporary library through export, lock, review and replay."""

import json
import tempfile
import unittest
import zlib
from pathlib import Path
from struct import pack
from unittest.mock import patch

from references.script import ReferenceDB
from references.script.manage.batch import lock_batch
from references.script.manage.edit import annotate, mark_reviewed, register
from references.script.tests.test_edit import seed


def pixel(value):
    def chunk(tag, data):
        return pack(">I", len(data)) + tag + data + pack(">I", zlib.crc32(tag + data))

    header = pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes([0, value])))
        + chunk(b"IEND", b"")
    )


class BatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name) / "data"
        seed(self.data)
        file = self.data.parent / "frame.png"
        ids = []
        for n in (92, 31):
            file.write_bytes(pixel(n))
            ids.append(register(self.data, file, source="V2", frame=n)["id"])
        with ReferenceDB(self.data) as db:
            result = db.export("Armor_26", ids=ids)
        self.manifest = Path(result["manifest"])
        self.archive = self.data / "research/batches/Armor_26/B002.json"
        self.index = self.data / "research/batches.jsonl"

    def lock(self):
        return lock_batch(self.data, "Armor_26", "B002", self.manifest)

    def test_round_trip_no_overwrite(self):
        info = self.lock()
        self.assertEqual(info["count"], 2)
        self.assertEqual(self.archive.read_bytes(), self.manifest.read_bytes())
        prior = self.index.read_bytes()
        with self.assertRaises(ValueError):
            self.lock()
        self.assertEqual(prior, self.index.read_bytes())
        with ReferenceDB(self.data) as db:
            replay = db.export("Armor_26", batch="B002")
        items = json.loads(Path(replay["manifest"]).read_bytes())["items"]
        self.assertEqual(items, json.loads(self.manifest.read_bytes())["items"])
        self.assertEqual([item["frame"] for item in items], [92, 31])

    def test_reject_manifest_changes(self):
        original = self.manifest.read_bytes()
        cases = [
            ("header", {"count": 3}),
            ("header", {"number": "Frame_03"}),
            ("header", {"batch": "B003"}),
            ("item", {"position": 1}),
            ("item", {"id": "unknown"}),
            ("item", {"sha256": "0" * 64}),
            ("item", {"file": "../other.png"}),
            ("item", {"id": "VID-V2-000092"}),
        ]
        for level, change in cases:
            with self.subTest(change=change):
                doc = json.loads(original)
                (doc if level == "header" else doc["items"][1]).update(change)
                self.manifest.write_text(json.dumps(doc), encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.lock()
        self.manifest.write_bytes(original)
        (self.manifest.parent / "images/0001.png").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.lock()
        self.assertFalse(self.archive.exists())
        self.assertEqual(self.index.read_bytes(), b"")

    def test_rollback_and_existing_archive(self):
        with patch("references.script.manage.edit.build", side_effect=OSError("busy")):
            with self.assertRaises(OSError):
                self.lock()
        self.assertFalse(self.archive.exists())
        self.archive.parent.mkdir(parents=True, exist_ok=True)
        self.archive.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            self.lock()
        self.assertEqual(self.archive.read_bytes(), b"existing")
        self.assertEqual(self.index.read_bytes(), b"")

    def test_only_explicit_review_changes_status(self):
        key = "VID-V2-000092"
        annotate(
            self.data, dict(number="Armor_26", media_id=key, status="uncertain", evidence="无法定位")
        )
        with self.assertRaises(ValueError):
            mark_reviewed(self.data, key, " ")
        with ReferenceDB(self.data) as db:
            self.assertEqual(len(db.images(review_status="unreviewed")), 2)
        row = mark_reviewed(self.data, "V2_00092", "已查看全图，目标仍无法定位")
        with ReferenceDB(self.data) as db:
            self.assertEqual(db.image(key)["review"], [row])
            self.assertEqual(len(db.images(review_status="unreviewed")), 1)
        (saved,) = (self.data / "archive/edits").glob("*.json")
        history = json.loads(saved.read_bytes())
        self.assertEqual(history["before"]["review_status"], "unreviewed")
        self.assertEqual(history["after"], row)


if __name__ == "__main__":
    unittest.main()
