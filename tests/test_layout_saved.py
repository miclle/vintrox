"""Check the native, grouped delivery and reject stale reports without running FreeCAD."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from verify_layout import verify


class Saved(unittest.TestCase):
    def test_delivery(self):
        result = verify()
        self.assertTrue(result["readback_consistent"])
        self.assertTrue(result["static_no_positive_overlap"])
        self.assertEqual(result["blocked_after_release"], ["RemoveSub", "RemoveBatteryDirect"])
        self.assertFalse(result["physical_acceptance"])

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
