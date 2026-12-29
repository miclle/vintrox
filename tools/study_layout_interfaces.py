"""Compare closed exterior solids with a separate set of local relief trials."""

import FreeCAD as App
import Part

import argparse
from math import pi
from pathlib import Path

from layout_geometry import (
    DISC, INPUT, PANEL, SOURCE, WOOFER, Item, Obstacles, V, block, bounds,
    common_volume, digest, dimensions, mm, read, save, source_model, valid,
)

SHELL = "MainEnclosureShell"
ROOF = "SlopedUpperArmour"
TRIM = "TopSlotTrim"
REAR = (SHELL, "RearServicePanel", "RearRailCarrier")


def plate_and_flex(source, p):
    plate = source[PANEL]
    width, height, thickness = p["user_body_xzy"]
    if dimensions(plate) != [width, thickness, height]:
        raise ValueError("The real flat panel must retain its measured size")
    x, y, z, x1, back, top = bounds(plate)
    fw, ft = p["user_flex_width_thickness"]
    low, high = p["user_end_insets"]
    gap, margin = p["assumed_back_gap"], p["trial_clearance"]
    if gap < 0 or margin <= 0:
        raise ValueError("Invalid panel clearance")
    end = back + gap + ft
    flex = block(x, back + gap, z + low, x + fw, end, top - high)
    z0, z1 = p["trial_flex_exit_z"]
    reliefs = [
        block(x-margin, y-1, z-margin, x1+margin, back+margin, top+margin),
        block(x-margin, y-1, z+low-margin, x+fw+margin, end+margin, top-high+margin),
        block(x-margin, y-1, z0, p["trial_exit_end_x"], end+margin, z1),
    ]
    return {
        PANEL: Item("实测平面屏", plate, "display", "465a6e", "user"),
        "BackFlex": Item("屏背左侧排线板", flex, "display", "d59137", "user/inferred"),
    }, reliefs


def vertical_disc(diameter, thickness, y, low, high):
    """Exact continuous translation. The interior bore cannot reduce the swept boundary."""
    r = diameter / 2
    front = y - thickness / 2
    if high - low < r:
        raise ValueError("Expected a full insertion stroke")
    body = block(-r, front, low, r, front+thickness, high)
    caps = [Part.makeCylinder(r, thickness, V(0, front, z), V(0, 1, 0))
            for z in (low, high)]
    return body.fuse(caps).removeSplitter()


def optical(source, p):
    trim = source[TRIM]
    x0, y0, bottom, x1, y1, top = bounds(trim)
    hole = min(max(trim.Faces, key=lambda f: f.Area).Wires, key=lambda w: w.Length)
    old_x, old_y, _ = dimensions(hole)
    centre = hole.BoundBox.Center
    y = centre.y
    legacy = source[DISC].Solids[0].CenterOfMass
    width, height, depth = p["photo_xzy_assumed_axes"]
    entry = p["trial_top"]
    low = entry - height / 2
    diameter, thickness = p["disc_diameter_thickness"]
    if abs(centre.x) > 1e-5 or abs(legacy.x) > 1e-5 or p["photo_overall_z_recheck"] <= height:
        raise ValueError("Check drive axes, combination reading and slot centring")
    new_x, new_y = p["trial_opening_xy"]
    if new_x <= diameter or new_y < old_y or old_x >= new_x:
        raise ValueError("Trial opening must extend the source slot and pass the disc")
    cut = block(-new_x/2, y-new_y/2, entry, new_x/2, y+new_y/2, top+1)
    # Retain the two end lands. Fit the underside to the existing sloping skin.
    edge = (x1-x0-old_x)/2
    frame = block(-new_x/2-edge, y0, bottom, new_x/2+edge, y1, top)
    frame = frame.cut(cut).cut(source[ROOF]).removeSplitter()

    def drive_at(c):
        return block(-width/2, c-depth/2, entry-height, width/2, c+depth/2, entry)

    def travel(c):
        return vertical_disc(diameter, thickness, c, low, legacy.z)

    travel_body = travel(y)
    external = travel_body.common(block(-diameter, y-diameter, entry, diameter, y+diameter,
                                        legacy.z+diameter))
    finger_x, finger_y = p["trial_finger_width_depth"]
    finger_low = top + p["trial_above_trim"]
    hand = block(-finger_x/2, y-finger_y/2, finger_low,
                 finger_x/2, y+finger_y/2, legacy.z+diameter/2+30)
    trial = {
        "Drive": Item("光驱壳体读数 · 顶部进碟假设", drive_at(y), "optical", "a4bbca", "photo"),
        "DiscSweep": Item("光盘进退 · 全行程", travel_body, "motion", "3eaeba", "trial"),
        "DiscOutside": Item("光盘进退 · 机芯外段", external, "motion", "4ed2ec", "trial"),
        "FingerSpace": Item("退盘捏取与抽出空间", hand, "motion", "b396eb", "trial"),
        "OldDiscPath": Item("原占位方向 · 光盘进退对照", travel(legacy.y), "diagnosis",
                            "ea5945", "trial"),
        "OldDrive": Item("原占位方向 · 光驱对照", drive_at(legacy.y), "diagnosis",
                         "de7335", "trial"),
    }
    data = {
        "old_opening_xy": [old_x, old_y], "old_trim_width": mm(x1-x0),
        "old_disc_y": mm(legacy.y), "slot_y": mm(y), "axis_move_y": mm(y-legacy.y),
        "trial_opening_xy": [new_x, new_y], "new_trim_width": dimensions(frame)[0],
        "nominal_margin_each_xy": [(new_x-diameter)/2, (new_y-thickness)/2],
        "stroke_centre_z": [mm(legacy.z), low], "drive_top_z": entry,
        "disc_exposure_above_trim_for_trial_grip": p["trial_above_trim"] + p["trial_grip"],
        "drive_to_trim_top": mm(top-entry),
    }
    return trial, cut, frame, data


def audio(source, p):
    woofer = source[WOOFER]
    cylinder, = [f.Surface for f in woofer.Faces if isinstance(f.Surface, Part.Cylinder)]
    margin = p["trial_woofer_clearance"]
    axis = cylinder.Axis
    centre = woofer.Solids[0].CenterOfMass
    depth = woofer.Volume / (pi * cylinder.Radius**2)
    cut = Part.makeCylinder(cylinder.Radius + margin, depth+2*margin,
                            centre - axis*(depth/2+margin), axis)
    w, h, d = p["screenshot_pair_xzy_trial_axes"]
    # Test the original *pair* in one defined pose. No half-sized speaker inference.
    pair = block(-w/2, 126-d/2, 151-h/2, w/2, 126+d/2, 151+h/2)
    probes = {
        WOOFER: Item("喷口低音预留 · 未选型", woofer, "audio", "a885e4", "reserve"),
        "PairTrial": Item("整组音箱外接框 · 横放试探", pair, "diagnosis", "d75960", "listing"),
    }
    for side, sign, label in (("Left", -1, "左"), ("Right", 1, "右")):
        c = source["SpeakerRearSeal" + side].Solids[0].CenterOfMass
        probe = Part.makeCylinder(p["trial_side_probe_diameter"]/2, 70,
                                  V(sign*90, c.y, c.z), V(sign, 0, 0))
        probes[side+"Outlet"] = Item(f"{label}侧向外通道探针", probe, "diagnosis",
                                    "ef6167", "trial")
    return probes, cut


def rear(p):
    start, y, end = p["start_y"], p["face_y"], p["plug_travel_end_y"]
    allowance = p["cut_clearance"]
    parts, cuts = {}, []
    for suffix, z, color in zip(("L", "R"), p["rca_z"], ("eee6d6", "e2483c"), strict=True):
        x = p["rca_x"]
        r = p["rca_diameter"]/2
        axis = V(0, 1, 0)
        channel = Part.makeCylinder(r, y-start, V(x, start, z), axis)
        cuts.append(Part.makeCylinder(r+allowance, y-start, V(x, start, z), axis))
        plug = Part.makeCylinder(p["rca_plug_diameter"]/2, end-y, V(x, y, z), axis)
        parts["Rca"+suffix] = Item(f"线路输出 {suffix} · 穿壳通道", channel, "rear", color, "trial")
        parts["Plug"+suffix] = Item(f"线路输出 {suffix} · 插拔", plug, "access", color, "trial")
    x, z = p["usb_c_xz"]

    def channel(a, b, size, gap=0):
        w, h = size
        return block(x-w/2-gap, a, z-h/2-gap, x+w/2+gap, b, z+h/2+gap)

    size = p["usb_c_width_height"]
    cuts.append(channel(start, y, size, allowance))
    parts["SingleInlet"] = Item("单一 USB-C 电源入口 · 穿壳通道", channel(start, y, size),
                                "rear", "3caac0", "trial")
    parts["InletPlug"] = Item("电源入口插拔", channel(y, end, p["usb_c_plug_width_height"]),
                              "access", "52c7dd", "trial")
    return parts, cuts


def interfaces(source, params):
    screen, rebates = plate_and_flex(source, params["panel"])
    media, slot, trim, info = optical(source, params["optical"])
    sound, relief = audio(source, params["audio"])
    ports, feedthroughs = rear(params["rear_trial"])
    cuts = {
        SHELL: rebates + [relief], ROOF: [rebates[0], slot],
        "RoofSideClosure_1": rebates[:2], "RoofSideClosure_001": [rebates[0]],
        "RearServicePanel": [], "RearRailCarrier": [],
    }
    for key in REAR:
        cuts[key].extend(feedthroughs)
    changes = {TRIM: valid(TRIM, trim)}
    for name, tools in cuts.items():
        shape = source[name]
        for tool in tools:
            shape = shape.cut(tool)
        changes[name] = valid(name, shape.removeSplitter())
    if any(len(s.Solids) != 1 for s in changes.values()):
        raise ValueError("Local relief split a shell part")
    items = {**screen, **media, **sound, **ports}
    for name, item in items.items():
        valid(name, item.shape)
    return items, changes, info


def exterior(source):
    return {k: s for k, s in source.items() if k not in (PANEL, DISC, WOOFER)}


def compare(source, items, changes, info):
    original = exterior(source)
    trial = {**original, **changes}
    stages = {}
    for key, objects in (("source", original), ("candidate", trial)):
        scene = Obstacles(objects)
        rows = {n: scene.measure(item.shape) for n, item in items.items()}
        rows["trim_to_roof_overlap_mm3"] = mm(common_volume(objects[ROOF], objects[TRIM]))
        rows["disc_to_handle_mm"] = mm(min(items["DiscSweep"].shape.distToShape(s)[0]
                                            for n, s in objects.items()
                                            if n.startswith(("Grip", "Handle"))))
        rows["woofer_to_main_mm"] = (0.0 if SHELL in rows[WOOFER]["intersections_mm3"] else
                                      mm(items[WOOFER].shape.distToShape(objects[SHELL])[0]))
        stages[key] = rows
    return {
        "source_sha256": digest(SOURCE), "units": "mm", "freecad": App.Version()[:3],
        "occ": Part.OCC_VERSION, "exterior_against_each_subject": len(original),
        "slot": info, "reliefs": {name: {"source_mm3": mm(source[name].Volume),
                                         "candidate_mm3": mm(s.Volume)} for name, s in changes.items()},
        **stages,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--inputs", type=Path, default=INPUT / "interfaces.json")
    args = parser.parse_args()
    p = read(args.inputs)
    doc, source = source_model(p)
    report = compare(source, *interfaces(source, p))
    report["inputs_sha256"] = digest(args.inputs)
    save(args.report, report)
    App.closeDocument(doc.Name)
    print(f"Compared {len(report['reliefs'])} local changes with the original. See {args.report}")


if __name__ == "__main__":
    main()
