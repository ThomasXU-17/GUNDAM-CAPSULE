"""End-to-end invariants for the migrated full collection, including CLI output."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from references.script import ReferenceDB


class Collection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = ReferenceDB()
        cls.addClassCleanup(cls.db.close)
        if len(cls.db.parts()) == 2:
            raise unittest.SkipTest("Only the pilot data is installed")

    def test_number_geometry_instance(self):
        db = self.db
        self.assertGreater(len(db.part("Armor_11")["instances"]), 1)
        self.assertEqual(len(db.part(instance="Armor_11")["instances"]), 1)
        self.assertEqual(db.step("A11")["step"], "A11")
        self.assertEqual(db.part("A11")["number"], "Armor_11")
        same_model = {r["id"] for r in db.images(geometry="Frame_21_L")}
        right_side = {r["id"] for r in db.images(instance="Frame_21_R")}
        self.assertTrue(right_side)
        self.assertLess(right_side, same_model)
        for image in db.images(instance="Frame_21_R"):
            self.assertTrue(all(r["instance"] == "Frame_21_R" for r in image["matches"]))

    def test_revision039_entries(self):
        active = {r["id"]: (r["role"], r["status"]) for r in self.db.research("A26")}
        self.assertEqual(active["EVAL-Armor_26-20261227"], ("auxiliary", "recorded"))
        for end, status in (("01-R001", "blocked"), ("01-R002", "blocked"), ("02-R001", "verified")):
            rec = "REC-Armor_26-20261227-" + end
            self.assertEqual(active[rec[:-5]], ("recommendation", "proposed"))
            self.assertEqual(active[rec], ("implementation", status))

    def test_pilot_and_empty_seat(self):
        bucket, pilot = "Cockpit_02_A", "Cockpit_02_H"
        frames = {row["id"]: row["matches"] for row in self.db.images(instance=pilot)}
        seat = {row["id"]: row["matches"] for row in self.db.images(instance=bucket)}
        self.assertEqual(len(frames), 29)
        self.assertEqual(set(frames), {row["id"] for row in self.db.images(geometry=pilot)})
        self.assertFalse(self.db.images(instance=pilot, origin="legacy"))
        for frame in ("VID-V1-004692", "VID-V2-005214"):
            self.assertIn(frame, frames)
            self.assertNotIn(frame, seat)
        same = "VID-V2-005106"
        sitting, = frames[same]
        empty, = seat[same]
        self.assertEqual((sitting["status"], empty["status"]), ("full", "partial"))
        self.assertLess(empty["x"] + empty["width"], sitting["x"])
        self.assertEqual(empty["id"], "REG-000969")

    def test_every_part_resolves(self):
        db = self.db
        for row in db.parts():
            with self.subTest(number=row["number"]):
                n = row["number"]
                self.assertGreaterEqual(len(db.manuals(n)), 2)
                images = db.images(n)
                self.assertEqual(len(images), row["visible_frames"])
                self.assertEqual(len(images), len({i["id"] for i in images}))
                self.assertTrue(all(m["matches"] for m in images))

    def test_all_steps(self):
        for row in self.db.rows("SELECT step FROM steps"):
            data = self.db.step(row["step"])
            self.assertTrue(data["manuals"])
            self.assertTrue(data["actions"])

    def test_visibility_and_history(self):
        db = self.db
        once = db.images(contains=["Armor_26", "Armor_21"])
        self.assertTrue(once)
        for item in once:
            self.assertEqual({r["number"] for r in item["matches"]}, {"Armor_26", "Armor_21"})
        for item in db.images("Armor_26", related=True):
            self.assertTrue(all(r["subject"] == "Armor_26" for r in item["matches"]))
        self.assertEqual(db.images("Armor_26", visibility="full", origin="legacy"), [])
        self.assertTrue(db.images("Armor_26", visibility="uncertain", origin="legacy"))

    def test_external_tables(self):
        db = self.db
        result = db.records("engineering/assembly/Paths.csv", where={"step": "M24"}, limit=2)
        self.assertGreater(result["total"], 2)
        self.assertTrue(all(x["data"]["step"] == "M24" for x in result["records"]))
        self.assertEqual(len(result["records"]), 2)
        self.assertRaises(ValueError, db.records, "../some.csv")
        self.assertRaises(ValueError, db.records, "archive/legacy/indices/Visibility.csv")
        self.assertTrue(db.search("面柱", limit=1))
        self.assertEqual(db.records("engineering/print/Pairs.csv")["total"], 0)

    def test_cli_from_other_directory(self):
        command = [sys.executable, "-B", str(Path(__file__).resolve().parents[1] / "ref.py")]
        result = subprocess.run(
            command + ["images", "--number", "Armor_26", "--source", "V2", "--json"],
            cwd=Path(__file__).parent,
            check=True,
            capture_output=True,
        )
        data = json.loads(result.stdout)
        self.assertEqual([r["frame"] for r in data], [11040, 11160, 11220, 11340, 11430])
        self.assertTrue(all(r["matches"] for r in data))
        failure = subprocess.run(command + ["part", "missing-number", "--json"], capture_output=True)
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("error", json.loads(failure.stderr))
