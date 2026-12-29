"""Read the saved FCStd ZIP, checks and exchange hashes without installing FreeCAD."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
from xml.etree import ElementTree
from zipfile import ZipFile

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


def verify(cad=CAD):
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
    require(len(parts) == native["unique_chinese_labels"] == native["parts"] == 820, "Part count changed")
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
    require(not geometry["new_bop_failures"] and geometry["checked_solids"] == 1047, "Native check failed")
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
    return {"readback_consistent": True, "parts": len(parts), "groups": len(groups),
            "step_solids": step["solids"], "native_solids": geometry["checked_solids"],
            "static_no_positive_overlap": fit["installed_clear_of_positive_overlap"],
            "blocked_after_release": [n for n, r in fit["service_checks"].items()
                                      if r["after_release"]["intersections_mm3"]],
            "requires_assumed_skin_removal": conditional,
            "physical_acceptance": False}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
