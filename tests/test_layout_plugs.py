"""Test the connector assumptions and preserve the parked-connector counterexamples."""

import json
import math
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from layout_lead_checks import necessary_length, verify_plugs
from verify_layout import CAD, archive_parts, read, verify_connected


class Connectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = CAD/"layout"
        cls.fit = read(cls.saved/"fit.json")
        cls.geometry = read(cls.saved/"readback.json")

    def test_length_bound(self):
        x, y = (1, 0, 0), (0, 1, 0)
        self.assertEqual(necessary_length((35, 0, 0), x, x, 10)[0], 35)
        for r in (4, 10, 12):
            for deg in (1, 30, 60, 90, 140, 180):
                angle = math.radians(deg)
                end = (math.cos(angle), math.sin(angle), 0)
                delta = (r*end[1], r*(1-end[0]), 0)
                lower, _ = necessary_length(delta, x, end, r)
                self.assertLessEqual(lower, r*angle+1e-9)
                self.assertGreaterEqual(lower, math.hypot(*delta))
        # A rigid change of exit directions cannot be hidden by a short chord.
        self.assertGreater(necessary_length((-6.5, 0, 30), x, (0, 0, 1), 10)[0], 42)
        with self.assertRaises(ValueError):
            necessary_length((30, 10, 0), x, y, 0)

    def test_staged_path(self):
        data = read(self.saved/"plugs.json")
        trial = data["together"]
        self.assertEqual(len(trial["parked_at_end"]), 7)
        self.assertEqual(len(trial["carried_while_connected"]), 4)
        first, second, core = [r for r in trial["steps"] if "members" in r]
        self.assertEqual(first["part_checks"]["FlexLink"]["single_box"]["intersections_mm3"],
                         {"MainEnclosureShell": 93.2979})
        self.assertEqual(first["part_checks"]["FlexLink"]["fixed"]["gap_mm"], 1.5)
        self.assertEqual(first["delta_xyz"][1]+second["delta_xyz"][1], -115)
        self.assertEqual(core["fixed"]["moving"], "UsbHub")
        self.assertEqual(core["fixed"]["gap_mm"], .72)
        self.assertEqual(core["other_plugs"]["gap_mm"], 3)
        self.assertEqual((len(first["removed_before"]), len(core["removed_before"])), (11, 26))
        self.assertEqual((len(first["members"]), len(core["members"])), (7, 20))
        self.assertEqual(len(core["parked_boxes"]), 6)
        for name in ("StorageLink", "HubLink"):
            separate = data["separate"]["length_tests"][name]
            self.assertLess(separate["max_chord_mm"], separate["centreline_mm"])
            self.assertGreater(separate["lower_bound_mm"], separate["centreline_mm"])
            self.assertEqual(trial["length_tests"][name]["minimum_shortfall_mm"], 0)

    def test_reject_stale_results(self):
        with TemporaryDirectory() as temp:
            candidate = Path(temp)
            for name in ("access", "joints", "routes"):
                (candidate/(name+".json")).symlink_to(self.saved/(name+".json"))
            for reason, path, value in (
                    ("parked plug", ["controls", "blocked", "RemoveStorage", "intersections_mm3"], {}),
                    ("ribbon", ["together", "steps", 1, "part_checks", "FlexLink", "segmented", "slice_boxes"], []),
                    ("moving group", ["together", "steps", 15, "members"], ["PiBoard", "Ssk"]),
                    ("service omission", ["together", "steps", 1, "removed_before"], ["MainEnclosureShell"]),
                    ("service omission", ["together", "steps", 15, "parked_boxes"], {}),
                    ("plug translation", ["together", "steps", 5, "delta_xyz"], [0, 31, 0]),
                    ("Blocked removal", ["together", "steps", 15, "fixed", "touching"], ["MainEnclosureShell"]),
                    ("Blocked removal", ["together", "steps", 15, "other_plugs", "gap_mm"], 0),
                    ("length evidence", ["separate", "length_tests", "HubLink", "minimum_shortfall_mm"], 0)):
                with self.subTest(path=path):
                    data = read(self.saved/"plugs.json")
                    row = data
                    for key in path[:-1]:
                        row = row[key]
                    row[path[-1]] = value
                    (candidate/"plugs.json").write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, reason):
                        verify_plugs(candidate, self.fit, self.geometry)

    def test_connected_sheet_uses_the_saved_positions(self):
        parts, _ = archive_parts(CAD/"vintrox-layout.FCStd")
        with TemporaryDirectory() as temp:
            board = Path(temp)
            (board/"connected.png").symlink_to(self.saved/"connected.png")
            for reason, view, field, value in (
                    ("Incomplete service assembly", "screen", "count", 729),
                    ("Incomplete service assembly", "module", "objects_sha256", "0"*64),
                    ("Wrong service motion", "ribbon", "motion", None),
                    ("Wrong service view", "reverse", "step", 2),
                    ("Wrong parked plug position", "withdraw", "parked_translations", {})):
                with self.subTest(view=view, field=field):
                    data = read(self.saved/"connected.json")
                    data["renders"][view][field] = value
                    (board/"connected.json").write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, reason):
                        verify_connected(board, self.saved, parts, self.geometry)


if __name__ == "__main__":
    unittest.main()
