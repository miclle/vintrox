"""Keep all unplugged connector bodies in the saved assembly during a full teardown trial."""

import FreeCAD as App
import Part

import argparse
from itertools import combinations
from math import dist, floor, prod, sqrt
from pathlib import Path

from layout_access import sweep_boxes
from layout_catalog import MODEL
from layout_geometry import (CAD, EPS_LENGTH, EPS_VOLUME, INPUT, Obstacles, V, block, bounds,
                             common_volume, digest, mm, read, save)
from layout_lead_checks import evaluate
from verify_layout import archive_parts, installed_names, require


# Reuse saved individual sweeps. Additional plug shifts and grouped motions
# are separate studies using the same installed bodies. Positive Y is rearward.
SEPARATE = (
    "RemoveWindow", "RemoveFront", "PullMiniHdmiPlug", "PullDisplayPowerPlug",
    ("MiniHdmiPlug", [0, 0, 3]), "RemoveDisplayDriver",
    "PullStoragePlug", "RemoveStorage", ("StoragePlug", [6, 0, 0]),
    "PullPiPowerPlug", "RemoveBatteryLift",
    "PullPiVideoPlug", "PullPiUsbPlug", "PullPiAudioPlug", "RemoveComputer",
    "RemoveHatch", "RemoveOptical",
    "PullHubUpPlug", "PullHubDrivePlug", "PullHubStoragePlug", "RemoveHub",
    ("MiniHdmiPlug", [-9, 0, 0]), ("MiniHdmiPlug", [0, 0, -15]),
    ("DisplayPowerPlug", [-9, 0, 0]), ("DisplayPowerPlug", [0, 0, -15]),
    ("StoragePlug", [-35, 0, 0]), ("HubStoragePlug", [-36, 0, 0]),
    ("PiAudioPlug", [0, 0, -15]), ("PiAudioPlug", [-13, 0, 0]),
    ("HubDrivePlug", [-36, 0, 0]), ("HubUpPlug", [-36, 0, 0]), ("HubUpPlug", [0, 0, -15]),
    ("PiUsbPlug", [0, 0, -15]), ("PiUsbPlug", [-13, 0, 0]),
    "RemoveLeftForward", "RemoveStereoForward",
    "PullDacPlug", ("DacPlug", [0, 0, -30]), "RemoveDacForward",
    "RemoveRightForward", "RemovePowerForward", "RemoveSubForward", "RemoveNozzle", "RemoveWoofer",
)


TOGETHER = (
    "RemoveWindow", "AdvanceScreen", "PullMiniHdmiPlug", "PullDisplayPowerPlug", "RemoveScreen",
    ("MiniHdmiPlug", [0, 30, 0]), ("DisplayPowerPlug", [0, 30, 0]),
    ("DisplayPowerPlug", [0, 0, 33]), ("MiniHdmiPlug", [0, 0, 35]),
    "RemoveHatch", "RemoveOptical", "PullPiPowerPlug", "PullPiVideoPlug", "PullPiAudioPlug",
    "PullHubDrivePlug", "RemoveCore", "RemoveBatteryLift",
    ("MiniHdmiPlug", [-9, 0, 0]), ("MiniHdmiPlug", [0, 0, -53]),
    ("DisplayPowerPlug", [-9, 0, 0]), ("DisplayPowerPlug", [0, 0, -48]),
    ("PiAudioPlug", [0, 0, -15]), ("PiAudioPlug", [-13, 0, 0]), ("HubDrivePlug", [-36, 0, 0]),
    "RemoveLeftForward", "RemoveStereoForward", "PullDacPlug", ("DacPlug", [0, 0, -30]),
    "RemoveDacForward", "RemoveRightForward", "RemovePowerForward", "RemoveSubForward",
    "RemoveNozzle", "RemoveWoofer",
)
GROUPED = ("RemoveComputer", "RemoveStorage", "RemoveHub")
LINKS = ("StorageLink", "HubLink")
DISPLAY = ("RemoveFront", "RemoveDisplayDriver")
LEADS = {"MiniHdmiPlug", "DisplayPowerPlug"}
TRAVEL = {"AdvanceScreen": [0, -30, 0], "RemoveScreen": [0, -85, 0], "RemoveCore": [0, -150, 0]}


def clear(sweep, obstacles, omit=(), allowed=()):
    result = obstacles.measure(sweep, omit=omit)
    require(not result["intersections_mm3"] and set(result["touching"]) <= set(allowed),
            f"Unexpected service interference {result}")
    if result["touching"]:
        beyond = obstacles.measure(sweep, omit=set(omit).union(result["touching"]))
        result.update(nearest=beyond["nearest"], gap_mm=beyond["gap_mm"])
    return result


def terminals(routes, plugs):
    # Use the same centreline endpoints as the saved sweeps, not box centres.
    found = {}
    for name, wire in routes.items():
        for i, part in enumerate(wire["between"]):
            if part in plugs:
                require(part not in found, f"Ambiguous connector {part}")
                a, b = wire["endpoints_xyz"]
                found[part] = (name, (b, a) if i else (a, b))
    require(found.keys() == plugs.keys(), "Missing wire endpoint")
    return found


def controls(shapes, checks, scene, routes, pulls):
    """Negative controls using the full release list for each independent service action."""
    stops = {}
    for name, step in pulls.items():
        obj = scene.shapes[name].copy()
        b = bounds(obj)
        require(abs(obj.Volume-prod(b[i+3]-b[i] for i in range(3))) < EPS_VOLUME, "Expected a box plug")
        obj.translate(V(*step))
        stops[name] = obj
    gaps = [shapes["Pull"+a].distToShape(shapes["Pull"+b])[0] for a, b in combinations(pulls, 2)]
    require(min(gaps) > EPS_LENGTH, "Plug withdrawal envelopes touch")
    end = Obstacles(stops)
    front = floor(min(b[1] for b in scene.boxes.values()))-1
    by_route = terminals(routes, pulls)
    blocked, front_trials = {}, {}
    pair_count = 0
    for key, row in checks.items():
        if not key.startswith("Remove") or not row["path_without_assumed_skin_removal"]:
            continue
        parked = stops.keys() & set(row["release"])
        pair_count += len(parked)
        hits = end.measure(shapes[key], omit=stops.keys()-parked, nearest=False)
        if hits["intersections_mm3"] or hits["touching"]:
            blocked[key] = hits
        pending = stops.keys() & set(row["disconnect"])
        for name in sorted(pending):
            wire, (tail, opposite) = by_route[name]
            moved = V(*tail) + V(*pulls[name])
            delta = front-bounds(stops[name])[4]
            final = moved+V(0, delta, 0)
            chord = max(dist(pt, opposite) for pt in (tail, moved, final))
            nominal = routes[wire]["centreline_mm"]
            sweep = sweep_boxes([stops[name]], [[0, delta, 0]], True)
            terminal = clear(sweep, end, omit=(stops.keys()-pending) | {name})
            before = scene.measure(sweep, omit=row["release"], nearest=False)
            after = clear(sweep, scene, omit=set(row["release"]) | set(row["moving"]))
            frozen = common_volume(stops[name], scene.shapes[wire])
            front_trials[name] = {"action": key, "wire": wire, "frozen_wire_intersection_mm3": mm(frozen),
                                  "other_unplugged_gap_mm": terminal.get("gap_mm"),
                                  "before_body": before, "after_body_gap_mm": after["gap_mm"],
                                  "front_translation_y_mm": mm(delta), "opposite_end_fixed_chord_mm": mm(chord),
                                  "centreline_mm": nominal, "minimum_extra_mm": mm(max(0, chord-nominal))}
    return {"pull_pairs": len(gaps), "minimum_pair_gap_mm": mm(min(gaps)),
            "parked_pairs": pair_count, "blocked": blocked, "front_plane_y_mm": front, "front": front_trials}


def ribbon_boxes(shape, delta):
    """The S curve occupies only part of its overall box. Bound every slice separately."""
    x0, y0, z0, x1, y1, z1 = bounds(shape)
    edges = [x0 + i*(x1-x0)/9 for i in range(10)]
    pieces = [shape.common(block(a, y0-1, z0-1, b, y1+1, z1+1)) for a, b in zip(edges, edges[1:])]
    require(all(obj.isValid() and len(obj.Solids) == 1 for obj in pieces)
            and abs(sum(obj.Volume for obj in pieces)-shape.Volume) < EPS_VOLUME, "Incomplete flat flex")
    sweep = sweep_boxes(pieces, [delta], False)
    require(sweep.isValid(), "Invalid segmented flex sweep")
    return sweep, {"full_volume_mm3": mm(shape.Volume), "slice_volume_mm3": mm(sum(obj.Volume for obj in pieces)),
                   "slice_boxes": [list(map(mm, bounds(obj))) for obj in pieces]}


def grouped_motion(action, members, scene, removed, parked, spares):
    delta = TRAVEL[action]
    per_part = {}
    plugs = Obstacles(parked)
    require(not members.intersection(removed | parked.keys()), "Incomplete moving group")
    for key in sorted(members):
        shape = scene.shapes[key]
        sweep = sweep_boxes([shape], [delta], True)
        record = {}
        if key == "FlexLink":
            record["single_box"] = scene.measure(sweep, omit=removed | parked.keys() | members, nearest=False)
            sweep, record["segmented"] = ribbon_boxes(shape, delta)
        fixed = clear(sweep, scene, removed | parked.keys() | members)
        others = clear(sweep, plugs)
        spare = clear(sweep, spares)
        if action != "AdvanceScreen":
            require(bounds(shape)[4]+delta[1] < min(b[1] for b in scene.boxes.values()), "Incomplete front exit")
        per_part[key] = {**record, "fixed": fixed, "other_plugs": others, "spare_gap_mm": spare["gap_mm"]}
    summary = {"other_plugs": {"intersections_mm3": {}, "touching": []}}
    for field in ("fixed", "other_plugs") if parked else ("fixed",):
        nearest = min(per_part, key=lambda key: per_part[key][field]["gap_mm"])
        summary[field] = {"moving": nearest, **per_part[nearest][field]}
    return {"action": action, "members": sorted(members), "delta_xyz": delta, **summary,
            "spare_gap_mm": min(r["spare_gap_mm"] for r in per_part.values()), "part_checks": per_part,
            "removed_before": sorted(removed), "parked_boxes": {k: list(map(mm, bounds(v))) for k, v in parked.items()}}


def group_stage(event, scene, checks, routes, parked, removed, done, spares):
    groups = GROUPED if event == "RemoveCore" else DISPLAY
    members = {k for name in groups for k in checks[name]["moving"]}
    if event == "RemoveCore":
        connectors = {p for key in LINKS for p in routes[key]["between"]}
        members.update(connectors, LINKS)
        removed.add("HubPower")
    else:
        members.add("FlexLink")
    if event == "AdvanceScreen":
        require("RemoveWindow" in done, "Screen frame still installed")
        members.update(LEADS)
        # Both leads must be able to change shape from here, before unplugging.
        removed.update(["VideoLink", "DriverPower"])
    else:
        done.update(groups)
        for name in groups:
            row = checks[name]
            require(set(row["requires"]) <= done and set(row["release"]) <= removed | parked.keys() | members,
                    f"Missing prerequisite for {name}")
    data = grouped_motion(event, members, scene, removed, parked, spares)
    if event == "AdvanceScreen":
        updated = dict(scene.shapes)
        for key in members:
            updated[key] = scene.shapes[key].copy()
            updated[key].translate(V(*TRAVEL[event]))
        scene = Obstacles(updated)
    else:
        removed.update(members)
    return data, scene


def replay(shapes, checks, scene, routes, pulls, spares, plan):
    parked, offsets = {}, {}
    done, removed = set(), set()
    steps = []
    for i, event in enumerate(plan, 1):
        if isinstance(event, str) and event in TRAVEL:
            data, scene = group_stage(event, scene, checks, routes, parked, removed, done, spares)
            steps.append({"index": i, **data})
            continue
        if isinstance(event, str):
            name = event
            spec = checks[name]
            require(spec["path_without_assumed_skin_removal"] and name not in done and set(spec["requires"]) <= done,
                    f"Unmet prerequisite for {name}")
            done.add(name)
            removed.update(set(spec["disconnect"])-pulls.keys())
            require(set(spec["release"]) <= removed | parked.keys() and not removed.intersection(spec["moving"]),
                    f"Premature removal for {name}")
            sweep = shapes[name]
            moving, allowed = spec["moving"], spec["after_release"]["touching"]
            plug = moving[0] if name.startswith("Pull") else None
            delta = pulls[plug] if plug else None
            if plug in LEADS and "RemoveFront" not in done:
                sweep = sweep.copy()
                sweep.translate(V(*TRAVEL["AdvanceScreen"]))
        else:
            plug, delta = event
            name, moving, allowed = "Shift"+plug, [plug], []
            sweep = sweep_boxes([parked[plug]], [delta], True)
        # Keep each moved connector in the obstacle set at its actual new position.
        fixed = clear(sweep, scene, removed | parked.keys() | set(moving), allowed)
        prior = clear(sweep, Obstacles(parked), moving)
        spare = clear(sweep, spares)
        result = {"index": i, "action": name, "fixed": fixed, "other_plugs": prior,
                  "nearest_spare": spare["nearest"], "spare_gap_mm": spare["gap_mm"]}
        if plug:
            offsets[plug] = offsets.get(plug, V()) + V(*delta)
            obj = scene.shapes[plug].copy()
            obj.translate(offsets[plug])
            require(abs(common_volume(sweep, obj)-obj.Volume) < EPS_VOLUME, "Plug leaves saved envelope")
            parked[plug] = obj
            result.update(delta_xyz=delta, end_box=list(map(mm, bounds(obj))))
        else:
            removed.update(moving)
        steps.append(result)
    carried = removed & pulls.keys()
    expected = {k for k, r in checks.items() if r["path_without_assumed_skin_removal"]}
    require(done == expected - {"Pull"+k for k in carried} and parked.keys() | carried == pulls.keys()
            and not carried.intersection(parked), "Incomplete service sequence")
    return {"steps": steps, "carried_while_connected": sorted(carried),
            "minimum_parked_gap_mm": min(r["other_plugs"]["gap_mm"] for r in steps if "gap_mm" in r["other_plugs"]),
            "minimum_spare_gap_mm": min(r["spare_gap_mm"] for r in steps), "parked_at_end": sorted(parked)}


def run(output):
    model = CAD/MODEL
    parts, _ = archive_parts(model)
    fit, audit, access = (read(INPUT/(k+".json")) for k in ("fit", "joints", "access"))
    require(audit["model"] == digest(model) and audit["fit"] == digest(INPUT/"fit.json")
            and fit["inputs_sha256"]["access"] == digest(INPUT/"access.json"), "Stale inputs")
    require(digest(INPUT/"routes.json") == fit["inputs_sha256"]["routes"], "Stale cable paths")
    paths = read(INPUT/"routes.json")["routes"]
    doc = App.openDocument(str(model))
    try:
        shapes = {k: doc.getObject(k).Shape for k in parts}
        installed = {k.removeprefix("Trial_"): shapes[k] for k in installed_names(parts)}
        require(len(installed) == 743, "Missing installed part")
        spares = Obstacles({k: block(*v["alternative"]["bounds"]) for k, v in audit["spare_access"]["boxes"].items()})
        args = shapes, fit["service_checks"], Obstacles(installed), fit["routes"], access["plug_stroke"]
        data = {"fcstd_sha256": digest(model), "fit_sha256": audit["fit"], "joints_sha256": digest(INPUT/"joints.json"),
                "freecad": App.Version()[:3], "occ": Part.OCC_VERSION, "script_sha256": digest(Path(__file__)),
                "controls": controls(*args),
                "limits": ["rigid plug envelopes, assumed releases", "flexing leads omitted when motion starts",
                           "length lower bounds only, not proof of cable motion", "no hand, latch or fastener clearance"]}
        ribbon = fit["routes"]["FlexLink"]
        a, b = ribbon["endpoints_xyz"]
        straight_y = sqrt(ribbon["centreline_mm"]**2-(a[0]-b[0])**2-(a[2]-b[2])**2)
        data["controls"]["flex_upper_limit_if_driver_fixed_mm"] = mm(straight_y-(b[1]-a[1]))
        for key, plan in (("separate", SEPARATE), ("together", TOGETHER)):
            result = replay(*args, spares, plan)
            result["length_tests"] = evaluate(result["steps"], fit, paths, set(access["plug_stroke"]))
            data[key] = result
        save(output, data)
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
