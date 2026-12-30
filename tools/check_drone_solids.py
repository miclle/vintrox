"""Read back an appearance candidate, its fixed interfaces and independent STEP."""
import FreeCAD as App
import Part

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from export_candidate_drone_meshes import saved_colors
from drone_nozzle_checks import CHEEKS, inspect_nozzles, nozzle_counts, refitted

LEGEND = {'UtilitySwitchPlateLeft': ('左侧外挂筒开关铭牌', 1),
          'UtilitySwitchTextLeft': ('左侧外挂筒开关标字', 6)}
LAMP = {'UtilityLEDLeft3': ('外挂筒青色指示灯 — 左侧·04', 1)}
INDEX = {'UtilitySwitchIndexLeft': ('左侧外挂筒拨钮红标', 1)}


def digest(path: Path) -> str:
    """Return the digest of a file as saved."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def visible(path: Path) -> set[str]:
    """Use actual GUI state saved in the native file."""
    with ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("GuiDocument.xml"))
    return {node.attrib["name"] for node in root.findall(".//ViewProvider")
            if node.find('./Properties/Property[@name="Visibility"]/Bool[@value="true"]')
            is not None}


def advanced(shape: Part.Shape) -> Counter:
    """Only compare BOP diagnostics against the same baseline object."""
    try:
        shape.check(True)
    except ValueError as error:
        lines = [line.strip() for line in str(error).splitlines() if line.startswith("Error in ")]
        return Counter(lines or [str(error)])
    return Counter()


def limits(shape: Part.Shape) -> list[float]:
    """Tight bounds avoid including the distant control points of splines."""
    box = shape.optimalBoundingBox(False, False)
    return [box.XMin, box.YMin, box.ZMin, box.XMax, box.YMax, box.ZMax]


def compare_bounds(first: list, second: list) -> float:
    return max(abs(a-b) for a, b in zip(first, second, strict=True))


def check_palette(base: Path, model: Path) -> dict:
    """Match saved diffuse RGB by object name, including matching sources of new objects."""
    with ZipFile(base) as old_zip, ZipFile(model) as new_zip:
        old = saved_colors(old_zip)
        new = saved_colors(new_zip)
    changed = sorted(n for n, rgb in old.items() if new.get(n) != rgb)
    for name, source in [('UtilitySwitchPlateLeft', 'CheekUtilityLabelRight'),
                         ('UtilitySwitchTextLeft', 'UtilityLegendRight'),
                         ('UtilityLEDLeft3', 'UtilityLEDLeft0'),
                         ('UtilitySwitchIndexLeft', 'UtilitySwitchRedLeft'),
                         ('LowerPodCheek_1', 'LowerPodClamp_1'),
                         ('LowerPodCheek_001', 'LowerPodClamp_001')]:
        if name in new and new[name] != old[source]:
            changed.append(name)
    if changed:
        raise ValueError(f"Unexpected native colour changes: {changed}")
    return dict(baseline_matched=len(old), current_features=len(new),
                distinct_rgb=len({tuple(rgb) for rgb in new.values()}),
                changed_native_rgb=changed)


def check_hubs(old: dict, new: dict) -> list:
    """A zero solid-to-solid distance alone does not exclude containment."""
    checks = []
    for side in ("Left", "Right"):
        neck = "SpeakerHubNeck"+side
        for other in ("SpeakerCentre"+side, "SpeakerVisualCone"+side):
            old_volume = old[neck].common(old[other]).Volume
            volume = new[neck].common(new[other]).Volume
            gap = new[neck].distToShape(new[other])[0]
            checks.append(dict(pair=[neck, other], before_common_mm3=old_volume,
                               common_mm3=volume, gap_mm=gap))
    return checks


def interfaces(old: dict, new: dict, changed: set[str], nozzles: dict) -> dict:
    """Recheck contacts incident to edited objects, with bounded surface distance."""
    boxes = {key: obj.optimalBoundingBox(False, False) for key, obj in old.items()}
    opened = []
    superseded = []
    count = 0
    worst = 0.0
    for a in sorted(changed):
        for b in sorted(old):
            if (b in changed and b <= a) or not boxes[a].intersect(boxes[b]):
                continue
            if old[a].distToShape(old[b])[0] > 1e-5:
                continue
            gap = new[a].distToShape(new[b])[0]
            count += 1
            if refitted(a, b, nozzles):
                # Record the old geometry even when a new seat replaces a collision.
                if gap > 1e-5:
                    superseded.append(dict(pair=[a, b], gap_mm=gap))
                continue
            worst = max(worst, gap)
            if gap > 1e-5:
                opened.append(dict(pair=[a, b], gap_mm=gap))
    result = dict(original_contacts=count, max_gap_mm=worst, opened=opened,
                  scope="Prior touching or intersecting surfaces of edited parts, not fit or print clearance")
    if nozzles:
        result.update(replaced_contacts=superseded,
                      scope="All prior contacts. Gap limit applies to retained mounts. Rebuilt nozzle "
                            "seats replace internal contacts and former frame intersections.")
    return result


def detail_contacts(shapes, recipe):
    """Explicitly remeasure the new lens seats, switch interfaces and shoulder joins."""
    pairs = [('UtilityCapLeft', 'UtilityLEDLeft'+str(i)) for i in range(4)]
    pairs.extend([('UtilityCapLeft', 'UtilityFrontLensLeft'),
                  ('UtilitySwitchPlateLeft', 'UtilityBarrelLeft'),
                  ('UtilitySwitchRedLeft', 'UtilityBarrelLeft'),
                  ('UtilityControlLeft', 'UtilityBarrelLeft'),
                  ('UtilityControlLeft', 'UtilityCollarLeft1'),
                  ('UtilityControlLeft', 'UtilityControlInsetLeft'),
                  ('UtilityControlInsetLeft', 'UtilityBarrelLeft'),
                  ('UtilityControlInsetLeft', 'UtilitySwitchLeft')])
    if INDEX.keys() <= shapes.keys():
        pairs.extend([('UtilitySwitchLeft', 'UtilitySwitchIndexLeft'),
                      ('UtilityCapLeft', 'UtilityIndicatorLeft')])
        pairs.extend([('UtilityCapLeft', 'UtilityCapRibLeft'+str(i)) for i in range(4)])
    for side in ('Left', 'Right'):
        pairs.append(('SideFrontSpine'+side, 'SideFrontSpineLiner'+side))
    if recipe.get("fitted_clamps"):
        pairs.extend([('SideFrontSpineLeft', 'LowerPodClamp_1'),
                      ('SideFrontSpineRight', 'LowerPodClamp_001')])
    if recipe.get("fitted_controls"):
        pairs.extend([('CheekDialLeft', 'CheekButtonLeft'), ('CheekDialRight', 'CheekKnobRight'),
                      ('CheekKnobRight', 'CheekKnobIndicatorRight')])
        pairs.extend(('CheekDialLeft', 'CheekArrowLeft'+str(i)) for i in range(4))
        for side in ('Left', 'Right'):
            cheek, back = 'FrontCheek'+side, 'VentBacking'+side
            ribs = ['CheekVentRib'+side+str(i) for i in range(10)]
            pairs.extend([(cheek, back), (cheek, 'CheekDial'+side)])
            pairs.extend((name, rib) for name in (cheek, back) for rib in ribs)
            pairs.extend(zip(ribs, ribs[1:]))
    for name, shape in shapes.items():
        if name.startswith('HoodMark'):
            side = 'Left' if shape.Solids[0].CenterOfMass.x < 0 else 'Right'
            pairs.extend([(name, 'HoodShoulderCrown'+side), (name, 'ProjectingBrow')])
    checks = []
    for a, b in sorted(pairs):
        gap = shapes[a].distToShape(shapes[b])[0]
        common = shapes[a].common(shapes[b]).Volume
        checks.append(dict(pair=[a, b], gap_mm=gap, common_mm3=common))
        if gap > 1e-5 or abs(common) > 1e-5:
            raise ValueError(f'Bad joint {a} and {b}, gap {gap}, overlap {common}')
    return checks


def grille_clearance(old, new):
    """Record both the grille correction and the nearby legacy intersections."""
    results = []
    for side in ('Left', 'Right'):
        body = 'FrontCheek'+side
        for item in ('VentBacking'+side, 'CheekDial'+side, 'BezelLip',
                     'ScreenBezel', 'BrowUnderside', 'ProjectingBrow'):
            before = old[body].common(old[item]).Volume
            volume = new[body].common(new[item]).Volume
            gap = new[body].distToShape(new[item])[0]
            results.append(dict(pair=[body, item], before_common_mm3=before,
                                common_mm3=volume, gap_mm=gap))
            if (volume > before+1e-3 or (item == 'BezelLip' and gap < 1e-5)):
                raise ValueError(f'New grille interference with {item} at {body}')
    return results


def verify(base: Path, model: Path, step: Path, build: Path) -> dict:
    """Validate independently reopened solids and unchanged physical inputs."""
    recipe = json.loads(build.read_bytes())
    if recipe["fcstd_sha256"] != digest(model) or recipe["baseline_fcstd_sha256"] != digest(base):
        raise ValueError("Stale build or source file")
    names = visible(model)
    added = set(recipe.get("added", []))
    original = visible(base)
    allowed = (set(), set(LEGEND), set(LEGEND | LAMP), set(LEGEND | LAMP | INDEX),
               set(LEGEND | LAMP | INDEX | CHEEKS))
    if added not in allowed or added & original or original | added != names:
        raise ValueError("Visible object set differs")
    changed = set(recipe["changed"])
    nozzles = nozzle_counts(names) if recipe.get("nested_nozzles") else {}
    if not nozzles.keys() <= changed:
        raise ValueError("Missing rebuilt nozzle geometry")
    if not added <= changed <= names or any(n.startswith(("ScreenPanel", "ActiveArea", "Support",
                                                "CentralSupportSeat")) for n in changed):
        raise ValueError("Unexpected change to the measured panel, supports or hidden objects")
    before = App.openDocument(str(base.resolve()))
    doc = App.openDocument(str(model.resolve()))
    try:
        def shapes(document):
            return {o.Name: o.Shape for o in document.Objects
                    if hasattr(o, "Shape") and not o.Shape.isNull()}

        old, new = shapes(before), shapes(doc)
        if old.keys() | added != new.keys() or len(before.Objects)+len(added) != len(doc.Objects):
            raise ValueError("Object count or names differ")
        invalid = [n for n, s in new.items() if not s.isValid() or not s.Solids]
        opened = [n for n, s in new.items() if not s.isClosed() or not all(x.isClosed() for x in s.Solids)]
        unchanged, regressions, labels = [], [], []
        for name, shape in new.items():
            if name in added:
                label, count = (LEGEND | LAMP | INDEX | CHEEKS)[name]
                if doc.getObject(name).Label != label:
                    labels.append(name)
                if len(shape.Solids) != count or advanced(shape):
                    regressions.append(name)
                continue
            src = old[name]
            if doc.getObject(name).Label != before.getObject(name).Label:
                labels.append(name)
            if nozzles.get(name, len(src.Solids)) != len(shape.Solids):
                raise ValueError(f"Solid count changed for {name}")
            if name in changed:
                if advanced(shape) - advanced(src):
                    regressions.append(name)
            elif (len(src.Faces) != len(shape.Faces)
                  or abs(shape.Volume-src.Volume) > max(1e-6, abs(src.Volume)*1e-8)
                  or any((a.CenterOfMass-b.CenterOfMass).Length > 1e-6
                         for a, b in zip(shape.Solids, src.Solids, strict=True))
                  or compare_bounds(limits(shape), limits(src)) > 1e-5):
                unchanged.append(name)
        contacts = interfaces({k: old[k] for k in original}, new, changed-added, nozzles)
        if nozzles:
            contacts["nozzles"] = inspect_nozzles(old, new)
        if recipe.get("recessed_hubs"):
            contacts["hub_seats"] = check_hubs(old, new)
        if added:
            plate = new["UtilitySwitchPlateLeft"]
            gaps = [plate.distToShape(new["UtilityBarrelLeft"])[0]]
            gaps.extend(plate.distToShape(letter)[0] for letter in new["UtilitySwitchTextLeft"].Solids)
            contacts["added_contact_gaps_mm"] = gaps
            if max(gaps) > 1e-5:
                raise ValueError("Detached plate or lettering")
        if LAMP.keys() <= added:
            contacts['details'] = detail_contacts(new, recipe)
        if recipe.get('full_side_rims'):
            contacts['grille_clearance'] = grille_clearance(old, new)
        print("Original contacts", contacts["original_contacts"], "Unexpected gaps", contacts["opened"], flush=True)
        shown = [new[n] for n in sorted(names)]
        source = Part.makeCompound(shown)
        exchange = Part.read(str(step.resolve()))
        a, b = limits(source), limits(exchange)
        panel = limits(new['ScreenPanel210x160x2'])
        active = limits(new['ActiveArea200x150'])
        if (compare_bounds(panel, [-105, -1, 70, 105, 1, 230]) > 1e-5
                or compare_bounds(active, [-100, -9, 75, 100, -8.2, 225]) > 1e-5):
            raise ValueError("Saved panel or active area differs from the measured input")
        source_volume = sum(x.Volume for x in source.Solids)
        step_volume = sum(x.Volume for x in exchange.Solids)
        report = dict(fcstd_sha256=digest(model), step_sha256=digest(step),
                      baseline_fcstd_sha256=digest(base), saved_objects=len(doc.Objects),
                      visible_objects=len(shown), visible_solids=len(source.Solids),
                      step_solids=len(exchange.Solids), all_shapes_valid=not invalid,
                      all_shapes_closed=not opened, invalid_objects=invalid, open_objects=opened,
                      step_valid=all(x.isValid() for x in exchange.Solids),
                      step_closed=all(x.isClosed() for x in exchange.Solids),
                      visible_volume_mm3=source_volume, step_volume_mm3=step_volume,
                      relative_volume_error=abs(source_volume-step_volume)/source_volume,
                      bbox_delta_mm=compare_bounds(a, b), bbox_min_mm=a[:3], bbox_max_mm=a[3:],
                      panel_bounds_mm=panel, active_area_bounds_mm=active,
                      palette=check_palette(base, model), changed_objects=len(changed),
                      unexpected_shape_changes=unchanged,
                      changed_labels=labels,
                      new_advanced_check_failures=regressions, interfaces=contacts)
    finally:
        App.closeDocument(doc.Name)
        App.closeDocument(before.Name)
    if recipe["fcstd_sha256"] != digest(model) or recipe["baseline_fcstd_sha256"] != digest(base):
        raise ValueError("A native file changed during readback")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "model", "step", "build", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    result = verify(args.base, args.model, args.step, args.build)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    if (not all(result[key] for key in ("all_shapes_valid", "all_shapes_closed",
                                        "step_valid", "step_closed"))
            or result["visible_solids"] != result["step_solids"]
            or result["bbox_delta_mm"] >= .01 or result["relative_volume_error"] >= .001
            or result["new_advanced_check_failures"] or result["unexpected_shape_changes"]
            or any(row["gap_mm"] > 1e-5 or abs(row["common_mm3"]) > 1e-5
                   for row in result["interfaces"].get("hub_seats", []))
            or result["interfaces"]["opened"] or result["changed_labels"]):
        raise SystemExit("Candidate readback failed. Inspect " + str(args.output))
    print("Verified", result["step_solids"], "solids")
