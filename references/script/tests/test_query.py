"""Regression tests run against the two-number pilot and the main collection."""

import unittest

from references.script import ReferenceDB


class Pilot(unittest.TestCase):
    def setUp(self):
        self.db = ReferenceDB()
        self.addCleanup(self.db.close)

    def test_armor(self):
        db = self.db
        self.assertEqual(db.part("面柱")["number"], "Armor_26")
        self.assertEqual([r["frame"] for r in db.images("A26")], [11040, 11160, 11220, 11340, 11430])
        self.assertIn(
            10920, [r["frame"] for r in db.images("Armor_26", visibility="occluded", source="V2")]
        )
        self.assertIn("VID-V2-010920", [r["id"] for r in db.images("Armor_26", related=True)])
        self.assertEqual(
            [r["status"] for r in db.regions("V2_11340") if r["number"] == "Armor_26"], ["partial"]
        )
        self.assertEqual(len(db.manuals("Armor_26")), 9)
        self.assertIn("Armor_26", db.step("M24")["parts"].split())
        self.assertIn("Armor_21", [r["neighbor"] for r in db.neighbors("A26")])
        history = db.research("A26", history=True)
        self.assertEqual(
            sorted(r["role"] for r in history if r["status"] == "archived"),
            ["auxiliary", "auxiliary", "independent", "independent", "review"],
        )
        # The original B001 batch still has one live gap. New assessments,
        # proposals and replies must remain visible alongside it.
        current = db.research("A26")
        self.assertEqual(current, [r for r in history if r["status"] != "archived"])
        self.assertEqual(
            [(r["id"], r["role"], r["status"]) for r in current if r["id"].startswith("Armor_26/B001/")],
            [("Armor_26/B001/gap", "gap", "unresolved")],
        )

    def test_frame(self):
        db = self.db
        part = db.part("Frame_03")
        self.assertEqual(len(part["instances"]), 6)
        self.assertEqual(part["visible_frames"], 29)
        for link in ("Frame_03_Link_L", "Frame_03_Link_R"):
            self.assertFalse(db.images(instance=link))
            self.assertFalse(db.images(geometry=link))
        for frame in ("V2_11919", "V2_11955"):
            rows = [r for r in db.regions(frame) if r["number"] == "Frame_03" and r["level"] == "number"]
            self.assertEqual(len(rows), 2)
            self.assertTrue(all(r["geometry"] is None and r["instance"] is None for r in rows))
        self.assertEqual(len(db.images(geometry="Frame_03_A")), 15)
        self.assertEqual(len(db.images(instance="Frame_03_Neck")), 2)
        self.assertTrue(db.engineering("Frame_03", version="v0.3.3")["iterations"])

    def test_intersection(self):
        db = self.db
        both = {x["id"] for x in db.images(contains=["Armor_26", "Frame_03"])}
        a, b = ({x["id"] for x in db.images(n)} for n in ("Armor_26", "Frame_03"))
        self.assertEqual(both, a & b)
        self.assertRaises(ValueError, db.images, number="unknown")
        self.assertRaises(ValueError, db.images, number="Armor_26", related=True, visibility="full")
