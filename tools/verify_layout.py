"""Check saved geometry, exchange and review boards without FreeCAD or Blender."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
from xml.etree import ElementTree
from zipfile import ZipFile

from layout_lead_checks import verify_plugs

CAD = Path(__file__).resolve().parents[1] / "cad"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def archive_parts(path):
    with ZipFile(path) as archive:
        tree = ElementTree.fromstring(archive.read("Document.xml"))
        gui = ElementTree.fromstring(archive.read("GuiDocument.xml"))
        objects = {o.get("name"): o for o in tree.findall("./ObjectData/Object")}
        providers = {o.get("name"): o.find("./Properties") for o in gui.findall(".//ViewProvider")}
        groups, parts = {}, {}
        for node in tree.findall("./Objects/Object"):
            key, kind = node.get("name"), node.get("type")
            if kind in ("Spreadsheet::Sheet", "App::FeaturePython"):
                continue
            props = objects[key].find("./Properties")
            view = providers[key]
            label = props.find('./Property[@name="Label"]/String').get("value")
            shown = view.find('./Property[@name="Visibility"]/Bool').get("value") == "true"
            if kind == "App::DocumentObjectGroup":
                members = [e.get("value") for e in props.findall('./Property[@name="Group"]/LinkList/Link')]
                groups[key.removeprefix("Layout_")] = {"members": members, "visible": shown, "label": label}
                continue
            require(kind in ("Part::Feature", "Part::Box"), f"Unexpected type {kind} in {key}")
            mat = view.find('./Property[@name="ShapeAppearance"]/MaterialList')
            raw = archive.read(mat.get("file"))
            require(mat.get("version") == "3" and len(raw) == 40 and struct.unpack_from("<I", raw)[0] == 1,
                    f"Expected one native material in {key}")
            color = struct.unpack_from("<I", raw, 8)[0]
            parts[key] = {"rgb": [(color >> s) & 255 for s in (24, 16, 8)],
                          "label": label, "visible": shown,
                          "transparency": int(view.find('./Property[@name="Transparency"]/Integer').get("value"))}
        if groups:
            assigned = Counter(k for row in groups.values() for k in row["members"])
            require(assigned == Counter(parts.keys()), "Missing or duplicated group membership")
            for group, row in groups.items():
                for key in row["members"]:
                    parts[key]["group"] = group
                    require(parts[key]["visible"] == row["visible"], f"Hidden child mismatch in {group}")
        return parts, groups


def installed_names(parts):
    """Assembly in use, including the hidden panel and the whole shell."""
    studies = {"original", "service", "motion", "pull", "space", "access", "diagnosis", "passage"}
    return {k for k, obj in parts.items() if obj["group"] not in studies}


def verify_joints(report, geometry, fit, spare):
    require(report["model"] == geometry["fcstd_sha256"] and report["fit"] == geometry["fit_sha256"],
            "Stale joint study")
    require(report["length_threshold_mm"] == report["volume_threshold_mm3"] == 1e-5
            and report["clip_pad_mm"] == .35 and report["installed_recheck"] == {
                "tested": 84, "positive_box_spans": 20, "local_overlap_mm3": []}, "Unverified contacts")
    joints = report["joints"]
    parents = {"Trial_"+k: k for k in fit["changed_shell_parts"]}
    parents.update({"Trial_"+k: v for k, v in fit["inserts"].items()})
    before, after = {}, {}
    for a, b, old, new, children in joints["rows"]:
        key = (a, b)
        require(a < b and key not in before and old is not None and children
                and round(sum(v for _, _, v in children), 5) == new, f"Invalid joint {key}")
        before[key] = old
        for x, y, v in children:
            require(x < y and (x, y) not in after and v >= 0
                    and sorted([parents.get(x, x), parents.get(y, y)]) == [a, b], "Incorrect split")
            after[x, y] = v
    for name, rows, pairs, narrow, count, corrections in (("source", before, 11925, 902, 200, 2),
                                                           ("trial", after, 15972, 1139, 204, 1)):
        stage = joints[name]
        retry = stage["recheck"]
        contacts = {k for k, v in rows.items() if v == 0}
        restored = {(a, b) for a, b, x, y in retry["local_overlap_mm3"]
                    if x == y == rows.get((a, b)) == 35.75859}
        require(stage["pairs"] == pairs and stage["narrow_phase_pairs"] == narrow
                and len(rows)-len(contacts) == stage["overlaps"] == count
                and stage["raw_overlaps"] == count-corrections
                and retry["tested"] == len(stage["raw_contacts"]) == 29 and retry["positive_box_spans"] == 25
                and len(restored) == len(retry["local_overlap_mm3"]) == corrections
                and contacts == set(map(tuple, stage["contacts"]))
                and contacts | restored == set(map(tuple, stage["raw_contacts"])), "Missing joint correction")
        for side in ("1", "001"):
            shell = "MainEnclosureShell" if name == "source" else "Trial_MainEnclosureShell"
            require(("LowerPodCheek_"+side, shell) in contacts, "Missing side plate contact")
    for side, panel in (("Left", "RoofSideClosure_1"), ("Right", "RoofSideClosure_001")):
        base = "SideSocketBase"+side
        checks = report["sockets"][side]["checked"]
        require(before[panel, base] == after[base, "Trial_"+panel] == 35.75859
                and checks.keys() == {base, panel, "Trial_"+panel}
                and all(r["contained_mm3"] == .72 for r in checks.values()), "Missing socket witness")
    higher = [[a, b] for a, b, x, y, _ in joints["rows"] if y > x+1e-5]
    changed = [(a, b, x, y) for a, b, x, y, _ in joints["rows"] if (x == 0) != (y == 0)]
    require(higher == joints["higher_common_readings"] and len(higher) == 11 and not joints["lost_touching"]
            and not joints["new_pairs"] and not joints["separated_mm"]
            and changed == [("SlopedUpperArmour", "TopSlotTrim", 1837.98469, 0)], "Changed joint states")
    outside = joints["outside_parent_mm3"]
    gaps = joints["sibling_gap_mm"]
    require(outside.keys() == parents.keys() and {k: v for k, v in outside.items() if v}
            == {"Trial_TopSlotTrim": 337.48533} and gaps.keys() == set(fit["inserts"].values())
            and min(gaps.values()) >= .5, "Unexpected added material or lost gap")
    space = report["spare_access"]
    require((space["tested_per_box"], space["active_per_box"], space["installed"]) == (52, 44, 743)
            and space["boxes"].keys() == spare.keys(), "Missing access tests")
    for name, blocked, gap in (("LowerSpace", {"RemoveBatteryLift": 53460}, 3),
                               ("MidSpace", {"RemoveSubForward": 2280}, 2), ("UpperSpace", {}, 4)):
        row = space["boxes"][name]
        alt = row["alternative"]
        require(row["paths_without_assumed_skin_removal"]["intersections_mm3"] == blocked
                and blocked.items() <= row["all_probes"]["intersections_mm3"].items()
                and alt["bounds"] == [v + alt["offset"][i % 3] for i, v in enumerate(spare[name][1])]
                and alt["gap_mm"] == gap and not alt["intersections_mm3"] and not alt["touching"],
                f"Invalid spare space {name}")
    return {"original_pairs_checked": joints["source"]["pairs"], "trial_pairs_checked": joints["trial"]["pairs"],
            "existing_overlaps_by_source": joints["source"]["overlaps"],
            "trial_overlaps_by_source": sum(r[3] > 0 for r in joints["rows"]),
            "active_probes_per_spare_box": space["active_per_box"]}


def check_sheet(path, expected, height):
    require(digest(path) == expected, f"Wrong board {path.name}")
    with path.open("rb") as stream:
        require(stream.read(24) == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">II", 2400, height),
                f"Wrong size {path.name}")


def verify_boards(directory, parts, geometry, fit):
    record = read(directory/"previews.json")
    require(record["model"] == geometry["fcstd_sha256"] and record["fit_sha256"] == geometry["fit_sha256"],
            "Review boards use a different model or fit")
    require(set(record["scripts"]) == {"export_layout_views.py", "render_layout.py", "draw_layout.py",
                                       "render_layout.sh", "drone_materials.py", "render_drone_concept.py"},
            "Missing drawing source")
    for name, value in record["scripts"].items():
        require(digest(Path(__file__).parent/name) == value, f"Changed drawing script {name}")
    heights = {"overview.png": 1480, "wiring.png": 1630, "sections.png": 2240,
               "disc.png": 1670, "service.png": 1870, "covers.png": 1550}
    require(heights.keys() == record["sheets"].keys(), "Missing review board")
    for name, height in heights.items():
        check_sheet(directory/name, record["sheets"][name], height)
    renders = record["renders"]
    movements = {"window": ("RemoveWindow", [0, -115, 0]), "hatch": ("RemoveHatch", [0, 0, 155]),
                 "nozzle": ("RemoveNozzle", [0, 59.51021514, -86.50742335])}
    require(record["size"] == 2100 and record["samples"] == 64, "Incorrect render resolution or sampling")
    require(set(renders) == {"closed", "opened", "core", "looms", "back", "entry", "sockets", *movements},
            "Missing Cycles view")
    for first, second in (("opened", "closed"), ("looms", "core")):
        require(renders[first]["view"] == renders[second]["view"], f"Camera mismatch in {first}")
    full = installed_names(parts)
    core = {k for k in full if parts[k]["group"] not in {"trial", "shell", "base", "panel"}}
    require(len(full) == 743 and len(core) == 64, "Wrong assembly composition")
    for name, row in renders.items():
        if name not in movements:
            require(row["motion"] is None, f"Unrequested motion in {name}")
            continue
        action, delta = movements[name]
        group = row["motion"]
        members = fit["service_checks"][action]["moving"]
        keys = {"Trial_"+k if "Trial_"+k in full else k for k in members}
        require(group and group["action"] == action and group["moving"] == sorted(keys) and keys <= full,
                f"Wrong moving group in {name}")
        require(len(group["delta_mm"]) == 3 and all(abs(a-b) < 1e-6 for a, b in zip(group["delta_mm"], delta)),
                f"Wrong displacement in {name}")
    for names, keys in ((("closed", "entry", "sockets", *movements), full), (("core", "back"), core)):
        identity = hashlib.sha256("\n".join(sorted(keys)).encode()).hexdigest()
        for name in names:
            require(renders[name]["objects_sha256"] == identity and renders[name]["count"] == len(keys),
                    f"Incomplete assembly in {name}")
    # Cutaways intentionally hide obstructing parts. Lock both lists after visual inspection.
    for name, count, identity in (
            ("opened", 580, "7e24c654d578e0aa6cd58b1c3ddd42fd9da401da43228559faeb5dff6f211bbb"),
            ("looms", 53, "3c28ae47a3019a441bf21b59a6d9146e6cfd06bbd89db2ecac00dce41c52d4fe")):
        require(renders[name]["objects_sha256"] == identity and renders[name]["count"] == count,
                f"Incomplete cutaway in {name}")
    planes = {"centre": [0, 0], "plan": [2, 150], "upper": [2, 188], "cross": [1, 125], "mouth": [2, 268.9]}
    require({k: v[:2] for k, v in record["section_positions"].items()} == planes, "Unexpected section planes")
    require(record["section_object_counts"] == {"centre": 136, "plan": 126, "upper": 131, "cross": 101, "mouth": 11},
            "Incomplete CAD sections")
    return len(heights)


def verify_connected(directory, data, parts, geometry):
    """Recover each scene's membership and plug positions from the service sequence."""
    record = read(directory/"connected.json")
    require(record["model"] == geometry["fcstd_sha256"] and record["plugs_sha256"] == digest(data/"plugs.json"),
            "Stale connected service board")
    sources = {"render_layout_service.py", "draw_layout_service.py", "export_layout_views.py",
               "render_layout.py", "draw_layout.py", "drone_materials.py", "render_drone_concept.py"}
    require(record["scripts"] == {n: digest(Path(__file__).parent/n) for n in sources},
            "Changed service drawing script")
    check_sheet(directory/"connected.png", record["sheet_sha256"], 2130)
    cameras = read(data/"previews.json")["renders"]
    views = {"screen": ("closed", 2, 732), "ribbon": ("nozzle", 2, 7), "withdraw": ("window", 16, 717),
             "module": ("core", 16, 20), "reverse": ("back", 16, 20)}
    require(record["size"] == 2200 and record["samples"] == 64 and views.keys() == record["renders"].keys(),
            "Incomplete connected service views")
    assembly = {k.removeprefix("Trial_"): k for k in installed_names(parts)}
    steps = read(data/"plugs.json")["together"]["steps"]
    for name, (camera, index, count) in views.items():
        row, stage = record["renders"][name], steps[index-1]
        require(row["step"] == index and row["view"] == cameras[camera]["view"], f"Wrong service view {name}")
        members = {assembly[k] for k in stage["members"]}
        active = set(assembly.values()) - {assembly[k] for k in stage["removed_before"]}
        keys = active if name in ("screen", "withdraw") else members
        identity = hashlib.sha256("\n".join(sorted(keys)).encode()).hexdigest()
        require(members <= active and len(keys) == count == row["count"] and row["objects_sha256"] == identity,
                f"Incomplete service assembly {name}")
        motion = None if name in ("module", "reverse") else {
            "action": stage["action"], "moving": sorted(members), "delta_mm": stage["delta_xyz"]}
        require(row["motion"] == motion, f"Wrong service motion {name}")
        offsets = {}
        if name == "withdraw":
            require(len(stage["parked_boxes"]) == 6, "Missing parked plugs")
            for plug, box in stage["parked_boxes"].items():
                moves = [s for s in steps[:index-1] if s["action"] in ("Pull"+plug, "Shift"+plug)
                         or plug in s.get("members", [])]
                require(assembly[plug] in keys and moves and moves[-1]["end_box"] == box,
                        f"Untracked parked plug {plug}")
                offsets[assembly[plug]] = [sum(s["delta_xyz"][i] for s in moves) for i in range(3)]
        require(row["parked_translations"] == offsets, f"Wrong parked plug position {name}")
    return len(views)


def verify(cad=CAD, *, geometry_only=False, previews=None, service=None):
    data = cad/"layout"
    source = cad/"vintrox.FCStd"
    model = cad/"vintrox-layout.FCStd"
    native, geometry, fit = (read(data/f"{n}.json") for n in ("native", "readback", "fit"))
    step = native["step"]
    require(digest(source) == geometry["source_sha256"] == fit["source_sha256"], "Exterior changed")
    require(digest(model) == geometry["fcstd_sha256"] == native["fcstd_sha256"], "Wrong layout revision")
    require(digest(cad/"vintrox-layout-parts.step") == step["step_sha256"], "Wrong exchange file")
    require(digest(data/"fit.json") == geometry["fit_sha256"], "Fit differs from saved readback")
    require(set(fit["inputs_sha256"]) == {"access", "hardware", "interfaces", "routes"}, "Missing inputs")
    for key, expected in fit["inputs_sha256"].items():
        require(digest(data/(key+".json")) == expected, f"Changed input {key}")
    for name, expected in native["captures"].items():
        require(digest(data/name) == expected, f"Changed capture {name}")
    old, _ = archive_parts(source)
    parts, groups = archive_parts(model)
    require(len(parts) == native["unique_chinese_labels"] == native["parts"] == 822, "Part count changed")
    require(len(groups) == native["saved_groups"] == 23, "Incomplete groups")
    require(sum(p["visible"] for p in parts.values()) == native["visible_parts"] == 103, "Wrong opening view")
    require(len({tuple(p["rgb"]) for p in parts.values()}) == native["rgb_count"] == 119, "Palette changed")
    labels = {p["label"] for p in parts.values()}
    require(len(labels) == len(parts) and all(any("一" <= c <= "鿿" for c in s)
                                             and not set(s).intersection("?\ufffd") for s in labels),
            "Illegible or duplicate native label")
    require(len(old) == native["original_rgb_checked"] == geometry["original_parts"], "Wrong source")
    for key, obj in old.items():
        require(obj["rgb"] == parts[key]["rgb"], f"Changed source RGB {key}")
    require(sorted(k for k in old if k.startswith("SupportShaft")) == geometry["support_shafts"]
            and len(geometry["support_shafts"]) == 4, "Support set changed")
    require(set(groups["original"]["members"]) == set(fit["changed_shell_parts"]), "Wrong original group")
    parents = {**{k: k for k in fit["changed_shell_parts"]}, **fit["inserts"]}
    require(set(groups["trial"]["members"]) == {"Trial_"+k for k in parents}, "Wrong trial group")
    for key, parent in parents.items():
        require(parts["Trial_"+key]["rgb"] == old[parent]["rgb"], f"Trial colour mismatch {key}")
    require(not geometry["new_bop_failures"] and geometry["checked_solids"] == 1028, "Native check failed")
    require(geometry["max_relative_volume_delta"] <= 1e-6 and geometry["max_bounds_delta_mm"] <= 1e-5
            and geometry["max_center_delta_mm"] <= 1e-5, "Geometry changed")
    require(not step["unmatched"] and geometry["exchange_solids"] == step["solids"] == 90
            and step["objects"] == 89 and step["rgb_count"] == 36 and step["faces"] == 1119
            and step["max_center_delta_mm"] <= .02 and step["max_bbox_delta_mm"] <= .02
            and step["max_relative_volume_delta"] <= .001, "STEP check failed")
    clear = (not fit["peer_checks"]["overlap_mm3"]
             and all(not row["trial"]["intersections_mm3"] for row in fit["shell_checks"].values()))
    require(clear and fit["installed_clear_of_positive_overlap"] == clear, "Unresolved layout interference")
    checks = fit["service_checks"]
    require(len(checks) == 36, "Missing motion checks")

    def requires_skin(name):
        row = checks[name]
        return row["assumed_skin_removal"] or any(requires_skin(k) for k in row["requires"])

    conditional = [key for key in checks if requires_skin(key)]
    for key, row in checks.items():
        if row["path_without_assumed_skin_removal"]:
            require(key not in conditional and row["above_foot_plane_mm"] > 0
                    and not row["after_release"]["intersections_mm3"]
                    and all(checks[parent]["path_without_assumed_skin_removal"] for parent in row["requires"]),
                    f"Unproven removal path {key}")
    for name in ("RemoveWindow", "RemoveHatch", "RemoveNozzle"):
        require(not checks[name]["release"] and checks[name]["path_without_assumed_skin_removal"]
                and checks[name]["after_release"]["gap_mm"] >= .5, f"Obstructed cover {name}")
    throat = fit["skin_witnesses"]["BassInnerThroat"]
    obstacles = throat["moved_by_obstacle_mm3"]
    checked = {"BassNozzleShell", "BassNozzleRolledLip", "BassNozzleMouthRing", "BassSpeakerGasket"}
    checked.update(f"NozzlePetal{i}" for i in range(12))
    petals = {k for k in old if k.startswith("NozzlePetal")}
    moving = checks["RemoveNozzle"]["moving"]
    require(len(set(moving)) == len(moving) == 126 and len(petals) == 108
            and petals | {"BassDustCap", "BassVisualCone", "BassInnerThroat", "BassNozzleRolledLip"} <= set(moving)
            and obstacles.keys() == checked
            and throat["installed_mm3"] == 0 and obstacles["BassNozzleShell"] == 0
            and throat["obstacle"] == "NozzlePetal1"
            and obstacles[throat["obstacle"]] == throat["moved_mm3"] == 33.98054, "Incomplete nozzle withdrawal check")
    review = None
    if not geometry_only:
        from verify_layout_review import verify_review
        review = verify_review(cad, parts=parts, fit=fit)
    return {"readback_consistent": True, "parts": len(parts), "groups": len(groups),
            "assembled_exterior": review,
            "connector_motion": None if geometry_only else verify_plugs(data, fit, geometry),
            "joint_study": None if geometry_only else verify_joints(
                read(data/"joints.json"), geometry, fit, read(data/"access.json")["spare_trials"]),
            "review_boards_checked": 0 if geometry_only else verify_boards(previews or data, parts, geometry, fit),
            "connected_views_checked": 0 if geometry_only else verify_connected(service or data, data, parts, geometry),
            "step_solids": step["solids"], "native_solids": geometry["checked_solids"],
            "static_no_positive_overlap": fit["installed_clear_of_positive_overlap"],
            "blocked_after_release": [n for n, r in fit["service_checks"].items()
                                      if r["after_release"]["intersections_mm3"]],
            "requires_assumed_skin_removal": conditional,
            "physical_acceptance": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--geometry-only", action="store_true", help="Skip derived joint and image audits")
    choice.add_argument("--previews", type=Path, help="Check new boards before replacing the delivered images")
    choice.add_argument("--service", type=Path, help="Check a newly rendered connected service board")
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
