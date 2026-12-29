"""Regression tests on the saved interior study, including its negative controls."""

import hashlib
import json
import math
from pathlib import Path
import unittest

CAD = Path(__file__).resolve().parents[1] / "cad"
DIR = CAD / "layout"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Fit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((DIR / "fit.json").read_text())
        cls.checks = cls.data["shell_checks"]
        cls.probes = cls.data["probe_checks"]
        cls.service = cls.data["service_checks"]

    def test_input_identity(self):
        self.assertEqual(self.data["source_sha256"], digest(CAD / "vintrox.FCStd"))
        self.assertEqual(self.data["inputs_sha256"],
                         {key: digest(DIR/(key+".json")) for key in ("interfaces", "hardware", "routes", "access")})

    def test_static(self):
        self.assertEqual(len(self.data["changed_shell_parts"]), 13)
        self.assertEqual(len(self.checks), 65)
        self.assertEqual(self.data["shell_pairs_per_state"], len(self.checks)*670)
        self.assertEqual(self.data["peer_checks"]["tested_pairs"], math.comb(len(self.checks), 2))
        self.assertTrue(self.data["installed_clear_of_positive_overlap"])
        self.assertFalse(self.data["peer_checks"]["overlap_mm3"])
        self.assertEqual(sum(bool(r["original"]["intersections_mm3"]) for r in self.checks.values()), 8)
        for key, row in self.checks.items():
            self.assertFalse(row["trial"]["intersections_mm3"], key)
            if key == "WooferEnvelope_D88_Depth40":
                self.assertEqual(row["trial"]["touching"], ["WooferMountSeat"])
            else:
                self.assertGreaterEqual(row["trial"]["gap_mm"], 0.59, key)

    def test_cable_terminations(self):
        peer = self.data["peer_checks"]
        contacts = {tuple(sorted(pair)) for pair in peer["touching"]}
        self.assertEqual(len(self.data["routes"]), 21)
        for key, wire in self.data["routes"].items():
            endpoints = {name for pair in contacts if key in pair for name in pair if name != key}
            self.assertEqual(set(wire["between"]), endpoints, key)
            self.assertGreater(wire["centreline_mm"], 0)
        self.assertGreater(self.checks["DigitalAudio"]["trial"]["gap_mm"], 2)
        self.assertLess(self.data["sensitivity"]["digital_audio_before"]["gap_mm"], .1)

    def test_audio_cable_choices(self):
        self.assertEqual(self.service["PullPiUsbPlug"]["after_release"]["touching"], ["PiUsb3"])
        self.assertEqual(self.service["PullPiAudioPlug"]["after_release"]["touching"], ["PiUsb2"])
        self.assertEqual(self.service["PullDacPlug"]["after_release"]["touching"], ["Dac"])
        self.assertEqual(self.data["routes"]["DigitalAudio"]["between"], ["PiAudioPlug", "DacPlug"])
        sensitivity = self.data["sensitivity"]
        failed = sensitivity["usb_early_bend"]["peers_without_usb_audio"]
        self.assertGreater(failed["intersections_mm3"]["StereoAmp"], 0)
        other = sensitivity["gpio_alternative"]["peers_without_usb_audio"]
        self.assertEqual(other["touching"], ["Dac", "PiGpio"])
        self.assertFalse(other["intersections_mm3"])

    def test_moving_disc_and_audio(self):
        self.assertEqual(set(self.probes["DiscSweep"]["intersections_mm3"]), {"Drive"})
        self.assertEqual(self.probes["DiscOutside"]["touching"], ["Drive"])
        self.assertAlmostEqual(self.probes["DiscOutside"]["beyond_contacts"]["gap_mm"], 1.9)
        self.assertGreater(len(self.probes["PairTrial"]["intersections_mm3"]), 48)
        self.assertGreater(self.data["audio"]["woofer_before_mm3"], 28)
        self.assertEqual(self.data["audio"]["woofer_after_mm3"], 0)
        for side in ("Left", "Right"):
            self.assertIn("WingEdge"+side, self.probes[side+"Outlet"]["intersections_mm3"])
            for i in range(1, 6):
                r = self.probes[f"Port{side}{i}"]
                self.assertEqual(r["touching"], [side+"Space"])
                self.assertFalse(r["intersections_mm3"])
                self.assertGreater(r["beyond_contacts"]["gap_mm"], .48)

    def test_access(self):
        self.assertEqual(len(self.service), 27)
        for key, result in self.service.items():
            self.assertTrue(result["installed"]["intersections_mm3"], key)
            self.assertFalse(set(result["moving"]) & set(result["release"]))
            blocked = result["after_release"]["intersections_mm3"]
            if key == "RemoveBatteryDirect":
                self.assertIn("MainEnclosureShell", blocked)
            elif key == "RemoveSub":
                self.assertIn("HandleGrip", blocked)
            else:
                self.assertFalse(blocked, key)
        self.assertGreater(self.service["RemoveBatteryLift"]["after_release"]["gap_mm"], 2.8)
        self.assertEqual(self.data["plug_pair_gap_mm"], 2.4)

    def test_woofer_service(self):
        row = self.service["RemoveWoofer"]
        self.assertIn("BassNozzleRolledLip", row["installed"]["intersections_mm3"])
        self.assertEqual(row["after_release"]["touching"], ["WooferMountSeat"])
        self.assertAlmostEqual(row["after_release"]["beyond_contacts"]["gap_mm"], 1)
        self.assertEqual(len(row["release"]), 114)
        for part in ("MainEnclosureShell", "RearLowerSlope"):
            cut = self.data["audio"]["woofer_motion"][part]
            self.assertGreater(cut["before_mm3"], 5)
            self.assertEqual(cut["after_mm3"], 0)

    def test_space_and_limits(self):
        v = self.data["reference_volume"]
        self.assertGreater(v["exterior_union_mm3"], 1700)
        self.assertAlmostEqual(v["box_mm3"], v["exterior_union_mm3"] + v["residual_mm3"]
                               + sum(v["in_box_mm3"].values()), places=3)
        for key in ("LowerSpace", "MidSpace", "UpperSpace"):
            self.assertGreaterEqual(self.probes[key]["gap_mm"], 2)
        checks = self.data["sensitivity"]
        self.assertTrue(checks["panel_gap_g"][-1]["intersections_mm3"])
        for key in ("Left", "Right"):
            self.assertIn("SideClosure"+key, checks[key+"_window_shell_only"][-1]["intersections_mm3"])


if __name__ == "__main__":
    unittest.main()
