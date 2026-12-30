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
        self.assertEqual(len(self.data["changed_shell_parts"]), 18)
        self.assertEqual(len(self.data["inserts"]), 6)
        self.assertEqual(len(self.checks), 65)
        self.assertEqual(self.data["outer_shapes"], {"original": 672, "trial": 678})
        self.assertEqual(self.data["shell_pairs"], {"original": len(self.checks)*672, "trial": len(self.checks)*678})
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
        self.assertEqual(len(self.service), 36)
        for key, result in self.service.items():
            self.assertEqual(bool(result["installed"]["intersections_mm3"]),
                             key not in ("RemoveWindow", "RemoveHatch", "RemoveNozzle"), key)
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

    def test_release_dependencies(self):
        for key, row in self.service.items():
            released = set(row["disconnect"]) | set(row["assumed_skin_removal"])
            for prior in row["requires"]:
                released.update(self.service[prior]["moving"], self.service[prior]["release"])
            self.assertEqual(released, set(row["release"]), key)
            self.assertGreater(row["above_foot_plane_mm"], 0)
        self.assertEqual(self.service["RemoveOptical"]["release"], ["DriveLink", "SlotHatch", "TopSlotTrim"])
        self.assertEqual(self.service["RemoveFront"]["requires"], ["RemoveWindow"])
        for name in ("Dac", "Stereo", "Power", "Left", "Right", "Sub"):
            row = self.service["Remove"+name+"Forward"]
            self.assertTrue(row["path_without_assumed_skin_removal"])
            self.assertNotIn("SlopedUpperArmour", row["release"])
            self.assertFalse(self.service["Remove"+name]["path_without_assumed_skin_removal"])
        self.assertFalse(self.service["RemoveSubBypass"]["path_without_assumed_skin_removal"])
        self.assertTrue(self.service["RemoveBatteryLift"]["path_without_assumed_skin_removal"])
        self.assertFalse(self.service["RemoveBatteryDirect"]["path_without_assumed_skin_removal"])

    def test_covers(self):
        for hit in self.data["skin_witnesses"].values():
            self.assertGreater(hit["moved_mm3"], 0)
        throat = self.data["skin_witnesses"]["BassInnerThroat"]
        self.assertEqual(throat["installed_mm3"], 0)
        self.assertAlmostEqual(sum(x*x for x in throat["movement_xyz"])**.5, 5, places=4)
        moved = throat["moved_by_obstacle_mm3"]
        self.assertEqual(moved["BassNozzleShell"], 0)
        self.assertEqual(set(moved), {f"NozzlePetal{i}" for i in range(12)} |
                         {"BassNozzleShell", "BassNozzleRolledLip", "BassNozzleMouthRing", "BassSpeakerGasket"})
        self.assertEqual([k for k, v in moved.items() if v > 0], ["NozzlePetal1"])
        self.assertEqual(moved[throat["obstacle"]], throat["moved_mm3"])
        kept = set()
        for name, count, gap in (("Window", 9, .5), ("Hatch", 2, .5), ("Nozzle", 126, .7)):
            row = self.service["Remove"+name]
            self.assertEqual(len(row["moving"]), count)
            self.assertFalse(row["release"])
            self.assertAlmostEqual(row["after_release"]["gap_mm"], gap)
            self.assertTrue(row["path_without_assumed_skin_removal"])
            kept.update(row["moving"])
        self.assertTrue(set(self.data["inserts"]) <= kept)
        self.assertTrue({"RearCyanLowerLeft", "RearCyanLowerRight", "BassWarningCaption"} <= kept)

    def test_woofer_service(self):
        nozzle = self.service["RemoveNozzle"]
        self.assertAlmostEqual(nozzle["above_foot_plane_mm"], 37.2693)
        self.assertTrue({"BassDustCap", "BassVisualCone", "BassInnerThroat"} <= set(nozzle["moving"]))
        row = self.service["RemoveWoofer"]
        self.assertIn("BassNozzleRolledLip", row["installed"]["intersections_mm3"])
        self.assertEqual(row["after_release"]["touching"], ["WooferMountSeat"])
        self.assertAlmostEqual(row["after_release"]["beyond_contacts"]["gap_mm"], 1)
        self.assertEqual(row["requires"], ["RemoveNozzle"])
        self.assertEqual(row["disconnect"], ["WooferPair"])
        self.assertTrue(row["path_without_assumed_skin_removal"])
        self.assertEqual(len(row["release"]), 127)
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
