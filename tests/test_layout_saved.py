"""Check the native, grouped delivery and reject stale reports without running FreeCAD."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from verify_layout import read, verify, verify_joints


class Saved(unittest.TestCase):
    def test_delivery(self):
        result = verify()
        self.assertTrue(result["readback_consistent"])
        self.assertTrue(result["static_no_positive_overlap"])
        self.assertEqual(result["review_boards_checked"], 6)
        self.assertEqual(result["joint_study"]["trial_overlaps_by_source"], 273)
        self.assertEqual(result["blocked_after_release"], ["RemoveSub", "RemoveBatteryDirect"])
        self.assertFalse(result["physical_acceptance"])

    def test_joints_and_service_space(self):
        data = ROOT/"cad/layout"
        inputs = read(data/"readback.json"), read(data/"fit.json"), read(data/"access.json")["spare_trials"]
        for error, keys, value in (
                ("Stale joint", ["model"], "0"*64),
                ("Unverified contacts", ["installed_recheck", "positive_box_spans"], 19),
                ("Missing joint correction", ["joints", "source", "recheck", "local_overlap_mm3"], []),
                ("Missing socket witness", ["sockets", "Left", "checked", "SideSocketBaseLeft", "contained_mm3"], 0),
                ("Unexpected added", ["joints", "outside_parent_mm3", "Trial_MainEnclosureShell"], .1),
                ("Invalid spare", ["spare_access", "boxes", "MidSpace", "alternative", "offset"], [0, 0, 0]),
                ("Invalid spare", ["spare_access", "boxes", "LowerSpace", "paths_without_assumed_skin_removal",
                                   "intersections_mm3"], {})):
            with self.subTest(keys=keys):
                report = read(data/"joints.json")
                row = report
                for key in keys[:-1]:
                    row = row[key]
                row[keys[-1]] = value
                with self.assertRaisesRegex(ValueError, error):
                    verify_joints(report, *inputs)

    def test_mismatched_boards(self):
        saved = ROOT/"cad/layout"
        with tempfile.TemporaryDirectory() as work:
            proof = Path(work)
            manifest = proof/"previews.json"
            for p in saved.glob("*.png"):
                (proof/p.name).symlink_to(p)
            for error, view, key, value in (
                    ("Camera mismatch", "opened", "view", [[0, 1, 0], [1, 2, 3], 662]),
                    ("Incomplete assembly", "closed", "count", 740),
                    ("Incomplete cutaway", "looms", "objects_sha256", "0"*64),
                    ("Wrong moving group", "nozzle", "moving", ["Trial_NozzleCover"]),
                    ("Wrong displacement", "hatch", "delta_mm", [0, 0, 154]),
                    ("Unrequested motion", "back", "motion", {"moving": ["Dac"]})):
                with self.subTest(view=view, key=key):
                    record = json.loads((saved/"previews.json").read_text())
                    target = record["renders"][view]
                    if key in ("moving", "delta_mm"):
                        target = target["motion"]
                    target[key] = value
                    manifest.write_text(json.dumps(record))
                    with self.assertRaisesRegex(ValueError, error):
                        verify(previews=proof)
            manifest.write_bytes((saved/"previews.json").read_bytes())
            (proof/"covers.png").unlink()
            (proof/"covers.png").symlink_to(saved/"overview.png")
            with self.assertRaisesRegex(ValueError, "Wrong board"):
                verify(previews=proof)

    def test_stale_files(self):
        with tempfile.TemporaryDirectory() as work:
            cad = Path(work)
            data = cad/"layout"
            data.mkdir()
            for p in (ROOT/"cad").glob("vintrox*"):
                (cad/p.name).symlink_to(p)
            for p in (ROOT/"cad/layout").glob("*"):
                (data/p.name).symlink_to(p)
            # Exercise mismatched exchange identity without writing to any original.
            native = data/"native.json"
            obj = json.loads(native.read_text())
            native.unlink()
            obj["step"]["step_sha256"] = "0"*64
            native.write_text(json.dumps(obj))
            with self.assertRaisesRegex(ValueError, "exchange"):
                verify(cad)
            native.unlink()
            native.symlink_to(ROOT/"cad/layout/native.json")
            (data/"routes.json").unlink()
            (data/"routes.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Changed input routes"):
                verify(cad)


if __name__ == "__main__":
    unittest.main()
