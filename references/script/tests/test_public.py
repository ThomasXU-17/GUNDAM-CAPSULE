"""A public checkout retains frame evidence, but only 221 files may be absent."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from references.script import ReferenceDB, build
from references.script.core.database import DATA, PUBLIC_INDEX, audit_migration
from references.script.tests.test_edit import seed


class PublicCollection(unittest.TestCase):
    def setUp(self):
        src = Path(os.getenv("GUNDAM_REFERENCE_DATA") or DATA)
        catalog = (src / "originals/manifest.jsonl").read_text(encoding="utf-8-sig")
        frames = [r for r in map(json.loads, catalog.splitlines()) if r["kind"] == "frame"]
        if len(frames) < 221:
            self.skipTest("The pilot collection has no full set of public frame metadata")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name) / "data"
        seed(self.data)
        self.manifest = self.data / "originals/manifest.jsonl"
        self.reviews = self.data / "observations/reviews.jsonl"
        self.marker = self.data / PUBLIC_INDEX
        self.external = {r["id"]: r["sha256"] for r in frames[:221]}
        self.media = frames[:221]
        self.manifest.write_text("".join(json.dumps(r) + "\n" for r in self.media), encoding="utf-8")
        self.reviews.write_text("".join(
            json.dumps(dict(media_id=key, review_status="reviewed", origin="test")) + "\n"
            for key in self.external
        ), encoding="utf-8")
        self.marker.write_text(json.dumps({"external_frames": self.external}), encoding="utf-8")

    def test_frame_metadata_and_rehydration(self):
        self.assertEqual(build(self.data)["missing_external_frames"], 221)
        with ReferenceDB(self.data) as db:
            frame = db.image("V2_11340")
            self.assertEqual((frame["external"], frame["available"], frame["timecode"]),
                             (True, False, "06:18.000"))
            self.assertEqual(len(db.images(source="V2")), 33)
            self.assertTrue(all(i["external"] and not i["available"] for i in db.images()))
            fake = self.data / frame["path"]
            fake.parent.mkdir(parents=True)
            fake.write_bytes(b"incorrect image bytes")
            with self.assertRaisesRegex(ValueError, "哈希不符"):
                db.check()

    def test_missing_local_or_unlisted_frame_is_an_error(self):
        self.marker.unlink()
        with self.assertRaisesRegex(ValueError, "无效资料路径"):
            build(self.data)
        self.marker.write_text(json.dumps({"external_frames": self.external}), encoding="utf-8")
        with self.manifest.open("a", encoding="utf-8") as out:
            out.write(json.dumps(dict(id="NEW", kind="frame", path="originals/videos/new.jpg",
                                      source="NEW", frame=0, sha256="0" * 64)) + "\n")
        with self.reviews.open("a", encoding="utf-8") as out:
            out.write(json.dumps(dict(media_id="NEW", review_status="unreviewed", origin="test")) + "\n")
        with self.assertRaisesRegex(ValueError, "new.jpg"):
            build(self.data)
        self.external.pop(next(iter(self.external)))
        self.external["NEW"] = "0" * 64
        self.marker.write_text(json.dumps({"external_frames": self.external}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "外部媒体"):
            build(self.data)

    def test_migration_exemption_is_scoped(self):
        ledger = self.data / "archive/migration/files.jsonl"
        ledger.parent.mkdir(parents=True)
        item = dict(action="local_only", old_path="references/video/frames/V1_02076.jpg",
                    new_path=None, old_sha256=self.media[0]["sha256"])
        ledger.write_text(json.dumps(item), encoding="utf-8")
        self.assertEqual(audit_migration(self.data)["local_only"], 1)
        item.update(old_path="references/report.md", old_sha256="0" * 64)
        ledger.write_text(json.dumps(item), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "迁移校验"):
            audit_migration(self.data)
