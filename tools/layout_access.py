"""Optional local acoustic passages and axis-aligned removal trials."""

from math import cos, pi, radians, sin

import Part

from layout_geometry import WOOFER, Item, V, block, bounds, common_volume, mm, valid
from study_layout_interfaces import SHELL

PLATE = "BassChamberBackplate"


def woofer_stroke(items, p, clearance=0):
    driver = items[WOOFER].shape
    surface, = [f.Surface for f in driver.Faces if isinstance(f.Surface, Part.Cylinder)]
    depth = driver.Volume / (pi*surface.Radius**2)
    axis, start = surface.Axis, surface.Center
    if (axis.y <= 0 or axis.z >= 0 or p["woofer_outward_travel"] <= 0
            or (start+axis*(depth/2)-driver.CenterOfMass).Length > 1e-5):
        raise ValueError("Recheck the woofer axis and extraction stroke")
    return Part.makeCylinder(surface.Radius+clearance, depth+p["woofer_outward_travel"]+2*clearance,
                             start-axis*clearance, axis)


def side_cutters(source, side, sign, p):
    c = source["SpeakerRearSeal"+side].Solids[0].CenterOfMass
    offset = p["straight_pitch_radius"]
    for angle in p["straight_angles_deg"]:
        y, z = c.y + offset*cos(radians(angle)), c.z + offset*sin(radians(angle))
        yield V(sign*p["port_start_abs_x"], y, z), V(sign, 0, 0), p["straight_diameter"]/2
    for y, z in p["oblique_entry_yz"]:
        axis = V(sign, 0, p["oblique_dz_per_mm"])
        yield V(sign*p["port_start_abs_x"], y, z), axis / axis.Length, p["oblique_diameter"]/2


def acoustic_trials(source, base_changes, items, p):
    """Work on separate replacement solids. Keep the original centreline probes."""
    changes = dict(base_changes)
    plate = source[PLATE]
    cylinder, = [f.Surface for f in plate.Faces if isinstance(f.Surface, Part.Cylinder)]
    bore = Part.makeCylinder(p["woofer_pilot_diameter"]/2, 24,
                             plate.Solids[0].CenterOfMass-cylinder.Axis*12, cylinder.Axis)
    lead = items["WooferPair"].shape
    changes[PLATE] = valid(PLATE, plate.cut(bore))
    data = {"woofer_before_mm3": mm(common_volume(plate, lead)),
            "woofer_after_mm3": mm(common_volume(changes[PLATE], lead)),
            "woofer_after_gap_mm": mm(changes[PLATE].distToShape(lead)[0])}
    # The existing recess clears the installed cylinder, but not its outward motion.
    stroke = woofer_stroke(items, p)
    cutter = woofer_stroke(items, p, p["woofer_removal_clearance"])
    data["woofer_motion"] = {}
    for name in (SHELL, "RearLowerSlope"):
        before = changes.get(name, source[name])
        after = before.cut(cutter)
        data["woofer_motion"][name] = {"before_mm3": mm(common_volume(before, stroke)),
                                       "after_mm3": mm(common_volume(after, stroke)),
                                       "removed_mm3": mm(before.Volume - after.Volume)}
        changes[name] = after
    probes = {}
    for side, label, sign in (("Left", "左", -1), ("Right", "右", 1)):
        area, apertures = 0, []
        names = [SHELL, "SpeakerRearSeal"+side, "SpeakerVisualCone"+side]
        for i, (origin, axis, radius) in enumerate(side_cutters(source, side, sign, p), start=1):
            length = p["port_length"]
            cutter = Part.makeCylinder(radius, length, origin, axis)
            # Trim the oblique starting face to the same plane as the reserved
            # speaker face. Keep the full circular section through every wall.
            probe = Part.makeCylinder(radius-p["probe_radial_margin"], length+4, origin-axis*4, axis)
            x0, x1 = sorted((origin.x, origin.x+sign*(length+4)))
            probe = probe.common(block(x0, 0, 0, x1, 240, 240))
            for name in names:
                before = changes.get(name, source[name])
                after = before.cut(cutter)
                if before.Volume - after.Volume < 1e-5:
                    raise ValueError(f"No material crossed in {name}, opening {i}")
                changes[name] = after
            area += pi * radius**2
            key = f"Port{side}{i}"
            probes[key] = Item(f"{label}侧出声通道试探 · {i}", probe, "passage", "4dced4", "trial")
            apertures.append({"key": key, "origin": list(map(mm, origin)), "direction": list(map(mm, axis)),
                              "hole_diameter": 2*radius})
        data[side] = {"sum_of_bore_sections_mm2": mm(area), "ports": apertures}
    for key, shape in changes.items():
        if len(valid(key, shape).Solids) != 1:
            raise ValueError(f"Unexpected split in {key}")
    return changes, probes, data


def sweep_boxes(shapes, moves, combine):
    """Sweep tight boxes along each motion leg. Rotation is deliberately not inferred."""
    boxes = [bounds(s) for shape in shapes for s in shape.Solids]
    if combine:
        boxes = [tuple((min if i < 3 else max)(b[i] for b in boxes) for i in range(6))]
    # Move the whole module using a common displacement. The optical package
    # keeps its narrow side ears separate so projections do not cross the slot.
    result = []
    for step in moves:
        if len(step) != 3 or sum(bool(k) for k in step) != 1:
            raise ValueError("Expected an axis-parallel nonzero translation")
        for b in boxes:
            limits = [v + (min if i < 3 else max)(0, step[i%3]) for i, v in enumerate(b)]
            result.append(block(*limits))
        boxes = [[v+step[i%3] for i, v in enumerate(b)] for b in boxes]
    return result[0].fuse(result[1:]).removeSplitter() if len(result) > 1 else result[0]


def access_trials(items, p):
    probes, moving = {}, {}
    probes["RemoveWoofer"] = Item("拆卸试探 · 低音沿喷口轴线抽出", woofer_stroke(items, p["audio_relief"]),
                                   "service", "f2b05d", "trial")
    moving["RemoveWoofer"] = [WOOFER]
    for name, (label, keys, moves) in p["service"].items():
        members = [key for key, item in items.items() if key in keys or "@"+item.group in keys]
        key = "Remove"+name
        shape = sweep_boxes([items[k].shape for k in members], moves, name == "Computer")
        probes[key] = Item(f"拆卸试探 · {label}", valid(key, shape), "service", "f2b05d", "trial")
        moving[key] = members
    for name, step in p["plug_stroke"].items():
        key = "Pull"+name
        item = items[name]
        shape = sweep_boxes([item.shape], [step], True)
        probes[key] = Item(f"拔出 · {item.label}", valid(key, shape), "pull", "e99e65", "trial")
        moving[key] = [name]
    for key, (label, xyzxyz) in p["spare_trials"].items():
        probes[key] = Item(f"空余试块 · {label}", block(*xyzxyz), "space", "62b798", "trial")
    return probes, moving
