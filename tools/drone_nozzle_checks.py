"""Read back the new leaf topology and check its actual seats, including both skins."""

import hashlib
import json
import re

CORE = {
    "BassNozzleShell", "BassNozzleMouthRing", "BassNozzleRolledLip",
    "BassInnerThroat", "BassSpeakerGasket", "BassVisualCone", "BassDustCap",
}
FRAME = {"RearServicePanel", "RearStructuralFrame", "RearRecessLiner"}
LIMIT = 1e-5
# From the unchanged objects of the saved flush mesh, independent of display order.
PRESERVED_MESH = "a2e30e65c807876760fde8687a940c5c5e882bcb4e3a36a8e8139f479c28b2ed"


def nozzle_counts(names):
    """The 12 + 14 + 14 original blades now each contain one main and one backing solid."""
    result = {}
    for name in names:
        pod = name.startswith("LowerPod") and not name.startswith("LowerPodClamp")
        if name in CORE or name.startswith("NozzlePetal") or pod:
            dual = re.fullmatch(r"NozzlePetal\d+|LowerPodRib_1_\d+", name)
            result[name] = 2 if dual else 1
    if len(result) != 233 or sum(result.values()) != 273:
        raise ValueError("Missing or unexpected nozzle parts")
    return result


def preserved_mesh_digest(path):
    """Check all non-nozzle vertices, faces and native colours against the previous delivery."""
    items = json.loads(path.read_bytes())["objects"]
    changed = nozzle_counts(item["name"] for item in items)
    rows = {}
    for item in items:
        if item["name"] not in changed:
            payload = json.dumps(item, separators=(",", ":")).encode()
            rows[item["name"]] = hashlib.sha256(payload).hexdigest()
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    if len(items) != 671 or len(rows) != 438 or digest != PRESERVED_MESH:
        raise ValueError("Visible geometry or finish changed outside the three nozzles")
    return digest


def compare_pods(doc, names):
    """Reflect saved left solids across X=0. Angular seams make vertex order unreliable."""
    import FreeCAD as App

    left, right = {}, {}
    for name in sorted(nozzle_counts(names)):
        if not name.startswith("LowerPod"):
            continue
        for index, solid in enumerate(doc.getObject(name).Shape.Solids):
            side = left if solid.CenterOfMass.x < 0 else right
            side[name, index] = solid
    if len(left) != 73 or len(right) != 73:
        raise ValueError("Expected 73 solids per small nozzle")
    pairs = []
    for (name, index), a in left.items():
        c = a.CenterOfMass
        target = App.Vector(-c.x, c.y, c.z)
        family = name.split("_")[0]+"_"
        candidates = [k for k in right if k[0].startswith(family)]
        key = min(candidates, key=lambda k: (target-right[k].CenterOfMass).Length)
        b = right.pop(key)
        reflected = a.mirror(App.Vector(), App.Vector(1, 0, 0))
        for extra in (reflected.cut(b), b.cut(reflected)):
            if not extra.isNull() and (not extra.isValid() or extra.Solids):
                raise ValueError(f"Pod mirror difference between {name}[{index}] and {key}")
        pairs.append(dict(left=[name, index], right=list(key), centre_delta_mm=(target-b.CenterOfMass).Length,
                          relative_volume_delta=abs(a.Volume-b.Volume)/max(a.Volume, b.Volume),
                          relative_area_delta=abs(a.Area-b.Area)/max(a.Area, b.Area)))
    return dict(plane="X=0", directed_cuts_without_solids=2*len(pairs), pairs=pairs)


def refitted(a, b, parts):
    """Separate the redesigned internal seats and old frame intrusions from retained mounts."""
    if a in parts and b in parts:
        return True
    if b in parts:
        a, b = b, a
    return a in parts and b in FRAME and (a == "BassSpeakerGasket" or a.startswith("NozzlePetal"))


def seats(names):
    """Map each solid to an actual seat in the redesigned model. Indices are per feature."""
    shell, lip, ring = "BassNozzleShell", "BassNozzleRolledLip", "BassNozzleMouthRing"
    for child, parent in ((lip, shell), (ring, lip), ("BassSpeakerGasket", lip),
                          ("BassInnerThroat", "BassSpeakerGasket"), ("BassVisualCone", "BassInnerThroat"),
                          ("BassDustCap", "BassVisualCone")):
        yield child, 0, parent
    for i in range(12):
        blade, inset = f"NozzlePetal{i}", f"NozzlePetalInset{i}"
        yield blade, 0, lip
        yield blade, 1, lip
        yield inset, 0, blade
        yield f"NozzlePetalHinge{i}", 0, ring
        yield f"NozzlePetalEndHem{i}", 0, blade
        yield f"NozzlePetalRidge{i}", 0, inset
        yield f"NozzlePetalRidge{i}", 0, f"NozzlePetalHinge{i}"
        for j in range(2):
            yield f"NozzlePetalGuide{i}_{j}", 0, inset
        for rail in sorted(k for k in names if k.startswith(f"NozzlePetalEdgeRail{i}_")):
            yield rail, 0, blade
    for code, left in (("1", True), ("001", False)):
        shell = "LowerPod_"+code
        yield shell, 0, "LowerPodClamp_"+code
        yield "LowerPodRim_"+code, 0, shell
        yield "LowerPodDiaphragm_"+code, 0, shell
        for i in range(14):
            suffix = str(i) if left else f"{i+1:03d}"
            blade = "LowerPodRib_1_"+suffix
            yield blade, 0, shell
            yield blade, 1, shell
            yield "LowerPodPetalRidge_1_"+suffix, 0, blade
            for end in (("2", "17") if left else ("001", "002")):
                yield f"LowerPodEdgeRail_1_{i}_{end}", 0, blade


def common_volume(first, second):
    overlap = first.common(second)
    if overlap.isNull():
        return 0.
    if not overlap.isValid() or overlap.Volume < -LIMIT:
        raise ValueError("Invalid solid intersection")
    return overlap.Volume


def inspect_nozzles(old, new):
    """Check the saved B-reps, including contacts between solids within one feature."""
    import Part

    counts = nozzle_counts(new)
    for name, count in counts.items():
        if len(new[name].Solids) != count:
            raise ValueError(f"Unexpected nozzle solid count for {name}")
    bodies = {(name, i): s for name in sorted(counts) for i, s in enumerate(new[name].Solids)}
    joints = list(seats(counts))
    attached = {(key, i) for key, i, _ in joints}
    if bodies.keys() - attached != {("BassNozzleShell", 0)}:
        raise ValueError("Incomplete nozzle attachment map")
    faces = []
    for key, i, parent in joints:
        child, seat = bodies[key, i], new[parent].Solids[0]
        gap = child.distToShape(seat)[0]
        # Solid common() alone returns zero both for a point and for an entire mating face.
        patch = Part.makeCompound(child.Faces).common(Part.makeCompound(seat.Faces))
        if gap > LIMIT or patch.isNull() or not patch.isValid() or patch.Area <= LIMIT:
            raise ValueError(f"Missing seating surface for {key}[{i}] on {parent}, gap {gap} mm")
        faces.append([key, i, parent, gap, patch.Area])
    print("Seated nozzle solids:", len(attached), flush=True)
    others = {k: s for k, s in new.items() if k not in counts}
    boxes = {k: s.optimalBoundingBox(False, False) for k, s in others.items()}
    local = {k: s.optimalBoundingBox(False, False) for k, s in bodies.items()}
    candidates = 0
    retained = []
    for key, solid in bodies.items():
        name, _ = key
        for second, shape in bodies.items():
            if key >= second or not local[key].intersect(local[second]):
                continue
            candidates += 1
            volume = common_volume(solid, shape)
            if volume > LIMIT:
                raise ValueError(f"Overlapping nozzle solids {key} and {second}: {volume}")
        for other in sorted(others):
            if not local[key].intersect(boxes[other]):
                continue
            candidates += 1
            volume = common_volume(solid, others[other])
            if volume <= LIMIT:
                continue
            # The unaltered root still crosses legacy skins, decorations and fasteners.
            if name != "BassNozzleShell" or other not in old:
                raise ValueError(f"New interference {key} with {other}: {volume}")
            prior = common_volume(old[name], old[other])
            if prior <= LIMIT or volume > prior*1.001:
                raise ValueError(f"Increased root interference with {other}: {prior} to {volume}")
            retained.append(dict(other=other, before_mm3=prior, after_mm3=volume))
    gaps_mm = {k: new["LowerPod_1"].distToShape(new[k])[0]
               for k in ("UtilityCapLeft", "UtilityCapRibLeft3", "UtilityCollarLeft0")}
    woofer = new["WooferEnvelope_D88_Depth40"]
    cone_gap = new["BassVisualCone"].distToShape(woofer)[0]
    if min(*gaps_mm.values(), cone_gap) <= LIMIT:
        raise ValueError("No clearance to barrel or woofer placeholder")
    return dict(objects=len(counts), solids=len(bodies), dual_leaf_pairs=40,
                checked_joints=len(joints), seated_solids=len(attached),
                max_gap_mm=max(r[3] for r in faces), min_contact_area_mm2=min(r[4] for r in faces),
                seats_child_index_parent_gap_mm_area_mm2=faces,
                exact_intersections=candidates, retained_root_intersections=retained,
                barrel_gaps_mm=gaps_mm, cone_to_woofer_mm=cone_gap,
                scope="Nozzle B-reps only. Legacy shell root overlaps listed, no manufacturing allowance.")
