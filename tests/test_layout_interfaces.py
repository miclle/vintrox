"""Contract tests for the saved geometry study. FreeCAD is needed only to regenerate it."""

import hashlib
import json
from pathlib import Path
import unittest

CAD = Path(__file__).resolve().parents[1] / "cad"
DIR = CAD / "layout"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Interfaces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((DIR / "interface-check.json").read_text())
        cls.old = cls.data["source"]
        cls.trial = cls.data["candidate"]

    def test_sources(self):
        self.assertEqual(self.data["source_sha256"], digest(CAD / "vintrox.FCStd"))
        self.assertEqual(self.data["inputs_sha256"], digest(DIR / "interfaces.json"))
        self.assertEqual(self.data["exterior_against_each_subject"], 672)
        self.assertEqual(len(self.data["reliefs"]), 7)
        self.assertFalse(any(k.startswith("Support") for k in self.data["reliefs"]))

    def test_optical_path(self):
        slot = self.data["slot"]
        self.assertEqual(slot["old_opening_xy"], [104.16, 5])
        self.assertEqual(slot["axis_move_y"], 16.4)
        self.assertEqual(slot["nominal_margin_each_xy"], [2, 1.9])
        self.assertIn("InstrumentMount", self.old["OldDrive"]["intersections_mm3"])
        self.assertGreater(self.old["OldDiscPath"]["intersections_mm3"]["SlopedUpperArmour"], 470)
        for path in ("DiscSweep", "DiscOutside"):
            self.assertEqual(set(self.old[path]["intersections_mm3"]), {"SlopedUpperArmour", "TopSlotTrim"})
            self.assertEqual(self.trial[path]["intersections_mm3"], {})
            self.assertAlmostEqual(self.trial[path]["gap_mm"], 1.9, places=4)
        self.assertEqual(self.trial["trim_to_roof_overlap_mm3"], 0)
        self.assertGreater(self.trial["disc_to_handle_mm"], 50)
        self.assertEqual(self.trial["FingerSpace"]["gap_mm"], 5)

    def test_static_relief(self):
        panel = "ScreenPanel210x160x2"
        self.assertEqual(len(self.old[panel]["intersections_mm3"]), 4)
        for name in (panel, "BackFlex", "RcaL", "RcaR", "SingleInlet"):
            self.assertIn("MainEnclosureShell", self.old[name]["intersections_mm3"])
            self.assertEqual(self.trial[name]["intersections_mm3"], {})
            self.assertAlmostEqual(self.trial[name]["gap_mm"], 0.6, places=4)
        woofer = "WooferEnvelope_D88_Depth40"
        self.assertIn("MainEnclosureShell", self.old[woofer]["intersections_mm3"])
        self.assertEqual(self.trial[woofer]["intersections_mm3"], {})
        self.assertEqual(self.trial[woofer]["touching"], ["WooferMountSeat"])
        self.assertGreaterEqual(self.trial["woofer_to_main_mm"], 0.999)

    def test_unresolved_audio(self):
        for stage in (self.old, self.trial):
            self.assertEqual(len(stage["PairTrial"]["intersections_mm3"]), 48)
            for side in ("Left", "Right"):
                hits = stage[side+"Outlet"]["intersections_mm3"]
                self.assertIn("SpeakerRearSeal"+side, hits)
                self.assertIn("MainEnclosureShell", hits)
                self.assertIn("WingEdge"+side, hits)


if __name__ == "__main__":
    unittest.main()
