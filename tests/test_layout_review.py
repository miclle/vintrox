"""Check the installed model against the complete reference set, even after rehashing."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from verify_layout import CAD, archive_parts, digest, read
from verify_layout_review import fingerprint, verify_review


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = CAD/"layout/review"
        cls.parts = archive_parts(CAD/"vintrox-layout.FCStd")[0]
        cls.fit = read(CAD/"layout/fit.json")

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.review = Path(tmp.name)
        self.data = read(self.saved/"audit.json")
        self.data.pop("source_record_sha256")
        for name in self.data["files"]:
            (self.review/name).symlink_to(self.saved/name)

    def verify(self):
        record = dict(self.data, source_record_sha256=fingerprint(self.data))
        (self.review/"audit.json").write_text(json.dumps(record))
        return verify_review(CAD, self.review, parts=self.parts, fit=self.fit)

    def test_limits(self):
        outcome = self.verify()
        self.assertFalse(outcome["orbit_target_met"])
        self.assertEqual(outcome["unchanged_marked_points"], 292)
        self.assertEqual(outcome["nozzle_profiles"], 12)
        self.assertEqual(self.data["nozzle_results"]["marks"], 158)
        self.assertEqual(outcome["traces_within_5_percent"], 40)
        self.assertEqual([r["frame"] for r in self.data["corners"]], [60, 180])
        orbit = self.data["silhouette"]["orbit"]
        self.assertEqual((orbit["improved"], orbit["equal"], orbit["worse"]), (6, 25, 29))
        self.assertEqual(orbit["corrected_px"]+orbit["new_error_px"], orbit["changed_px"])
        self.assertEqual(orbit["changed_px"], 1875)

    def test_reject_unapproved_omission(self):
        self.data["assembly"]["excluded"][-1] = "UtilityBarrelLeft"
        with self.assertRaisesRegex(ValueError, "excluded parts"):
            self.verify()

    def test_camera_change(self):
        self.data["silhouette"]["groups"]["stills"]["camera_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "mask readings"):
            self.verify()

    def test_unreported_error(self):
        self.data["corners"].pop()
        with self.assertRaises(ValueError):
            self.verify()

    def test_screen_width(self):
        self.data["traces"][10]["screen_width_px"] *= 2
        with self.assertRaisesRegex(ValueError, "Invalid fraction"):
            self.verify()

    def test_points(self):
        self.data["matching_points"]["loops"]["points"] -= 1
        with self.assertRaisesRegex(ValueError, "point comparison"):
            self.verify()

    def test_nozzle_camera(self):
        self.data["nozzle_results"]["camera_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "nozzle comparison"):
            self.verify()

    def test_nozzle_mark(self):
        self.data["nozzle_views"]["still-04"]["lower"]["tips"]["nearest_xy"][0] = [0, 0]
        with self.assertRaisesRegex(ValueError, "Nozzle edge distances"):
            self.verify()

    def test_nozzle_view_missing(self):
        self.data["nozzle_views"].pop("still-06")
        with self.assertRaisesRegex(ValueError, "Missing nozzle views"):
            self.verify()

    def test_mask_integrity(self):
        name = "masks.zip"
        target = self.review/name
        for changed in ("layout/045.pbm", "layout/still-01.pbm", "layout/sheet-02.pbm"):
            for drop in (True, False):
                with self.subTest(changed=changed, drop=drop):
                    target.unlink()
                    with ZipFile(self.saved/name) as old, ZipFile(target, "x") as new:
                        for row in old.infolist():
                            pixels = bytearray(old.read(row))
                            if row.filename == changed:
                                if drop:
                                    continue
                                pixels[pixels.index(10, 3)+1] ^= 128
                            new.writestr(row, pixels)
                    self.data["files"][name] = digest(target)
                    with self.assertRaises(KeyError if drop else ValueError):
                        self.verify()


if __name__ == "__main__":
    unittest.main()
