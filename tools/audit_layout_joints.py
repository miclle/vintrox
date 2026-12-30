"""Check the modified skin against the other saved parts and the spare boxes against access."""

import FreeCAD as App
import Part

import argparse
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

from layout_catalog import MODEL, candidate
from layout_geometry import (CAD, EPS_LENGTH, EPS_VOLUME, INPUT, Obstacles, V, block, bounds,
                             box_gap, common_volume, digest, mm, read, save)
from verify_layout import archive_parts, installed_names, require


# Alternative lower and centre positions are separate from the three saved
# stress tests. The shape and size of each test box remain unchanged.
RELOCATION = {"LowerSpace": [0, 116, 6], "MidSpace": [0, 0, -5], "UpperSpace": [0, 0, 0]}
CLIP_PAD = .35


def recheck_contacts(shapes, pairs):
    """Clip both operands before a bidirectional retry of possible tangencies.

    A zero-volume common on the whole curved roof and socket misses real
    overlap. The padded box contains their full bounding-box intersection.
    Preserve both readings, without enlarging either solid or its tolerance.
    """
    verified = {}
    for a, b in pairs:
        first, second = shapes[a], shapes[b]
        left, right = bounds(first), bounds(second)
        lo = [max(x, y) for x, y in zip(left[:3], right[:3])]
        hi = [min(x, y) for x, y in zip(left[3:], right[3:])]
        if any(y-x <= EPS_LENGTH for x, y in zip(lo, hi)):
            continue
        limit = block(*(x-CLIP_PAD for x in lo), *(y+CLIP_PAD for y in hi))
        x, y = first.common(limit), second.common(limit)
        require(x.isValid() and y.isValid() and x.Solids and y.Solids, f"Bad clip for {a}, {b}")
        v, w = common_volume(x, y), common_volume(y, x)
        require(abs(v-w) <= EPS_VOLUME, f"Conflicting local volumes for {a}, {b}")
        verified[a, b] = [mm(v), mm(w)]
    return {"tested": len(pairs), "positive_box_spans": len(verified),
            "local_overlap_mm3": [[*k, *v] for k, v in verified.items() if max(v) > 0]}


def socket_witnesses(shapes):
    """Independent inner boxes and Y sections of the original and replacement parts."""
    rows = {}
    for side, sign, roof in (("Left", -1, "RoofSideClosure_1"), ("Right", 1, "RoofSideClosure_001")):
        lo, hi = sorted((98.7*sign, 99.3*sign))
        test = block(lo, 190, 220.25, hi, 194, 220.55)
        z_values = (220.25, 220.75)
        lines = [Part.makeLine(V(99*sign, 174, z), V(99*sign, 208, z)) for z in z_values]
        checks = {}
        for name in ("SideSocketBase"+side, roof, candidate(roof)):
            obj = shapes[name]
            contained = common_volume(test, obj)
            require(abs(contained-test.Volume) <= EPS_VOLUME, f"Invalid overlap witness {name}")
            checks[name] = {"contained_mm3": mm(contained),
                            "section_length_mm": [mm(line.common(obj).Length) for line in lines]}
        rows[side] = {"box": list(map(mm, bounds(test))), "x": sign*99,
                      "y_range": [174, 208], "section_z": z_values, "checked": checks}
    return rows


def contacts(shapes, fixed, changed):
    """Only pairs with a changed endpoint can differ. Never sum unrelated overlaps."""
    names = fixed | changed
    boxes = {k: bounds(shapes[k]) for k in names}
    pairs = close = 0
    result = {}
    for a, b in combinations(sorted(names), 2):
        if a not in changed and b not in changed:
            continue
        pairs += 1
        if box_gap(boxes[a], boxes[b]) > EPS_LENGTH:
            continue
        close += 1
        volume = common_volume(shapes[a], shapes[b])
        if volume > EPS_VOLUME:
            result[a, b] = mm(volume)
        else:
            distance = shapes[a].distToShape(shapes[b])[0]
            require(distance >= 0, f"Invalid distance for {a}, {b}")
            if distance <= EPS_LENGTH:
                result[a, b] = 0.0
    print(f"{len(names)} parts, {pairs} pairs, {len(result)} contacts or overlaps", flush=True)
    surface = [k for k, value in result.items() if value == 0]
    retry = recheck_contacts(shapes, surface)
    for a, b, v, w in retry["local_overlap_mm3"]:
        result[a, b] = max(v, w)
    return {"parts": len(names), "pairs": pairs, "narrow_phase_pairs": close,
            "raw_overlaps": len(result)-len(surface), "raw_contacts": surface,
            "recheck": retry, "overlaps": sum(v > 0 for v in result.values()),
            "contacts": [pair for pair, value in result.items() if value == 0]}, result


def shell_changes(shapes, groups, fit):
    fixed = set(groups["shell"]["members"] + groups["base"]["members"])
    original = set(groups["original"]["members"])
    trial = set(groups["trial"]["members"])
    source, before = contacts(shapes, fixed, original)
    saved, after = contacts(shapes, fixed, trial)
    # A child belongs to its parent only for comparison. Keep its separate
    # volume and part name in the evidence, including the six parting gaps.
    parent = {candidate(k): k for k in original}
    parent.update({candidate(k): v for k, v in fit["inserts"].items()})
    require(parent.keys() == trial and original == set(fit["changed_shell_parts"]), "Wrong split parts")
    children = defaultdict(list)
    for name in sorted(fixed | trial):
        children[parent.get(name, name)].append(name)
    siblings = {}
    for k, pair in children.items():
        if len(pair) == 1:
            continue
        a, b = pair
        require((a, b) not in after, f"Overlapping or touching siblings: {a} and {b}")
        siblings[k] = mm(shapes[a].distToShape(shapes[b])[0])
    members = defaultdict(list)
    for (a, b), value in after.items():
        key = tuple(sorted((parent.get(a, a), parent.get(b, b))))
        members[key].append([a, b, value])

    # A trimmed surface can change numerical volume integration on a pair.
    # Check directly whether any material extends outside the original parent.
    outside = {}
    for name, base in sorted(parent.items()):
        remainder = shapes[name].cut(shapes[base])
        require(remainder.isValid(), f"Invalid parent difference in {name}")
        outside[name] = mm(remainder.Volume)
    rows, new, increased, lost, separated = [], [], [], [], []
    for key in sorted(before.keys() | members.keys()):
        old = before.get(key)
        parts = members.get(key, [])
        total = mm(sum(row[2] for row in parts)) if parts else None
        if old is None:
            new.append(key)
        if (total or 0) > (old or 0) + EPS_VOLUME:
            increased.append(key)
        if old == 0 and total is None:
            lost.append(key)
        if total is None:
            gap = min(shapes[a].distToShape(shapes[b])[0]
                      for a, b in product(children[key[0]], children[key[1]]))
            separated.append([*key, mm(gap)])
        rows.append([*key, old, total, parts])
    return {"source": source, "trial": saved, "sibling_gap_mm": siblings, "new_pairs": new,
            "higher_common_readings": increased, "outside_parent_mm3": outside, "lost_touching": lost,
            "separated_mm": separated, "columns": ["source_a", "source_b", "old_mm3", "new_mm3",
                                                   "new_pairs_with_volume_mm3"],
            "rows": rows}


def access_space(shapes, groups, fit, fixed):
    # First account for all movements, then separate blocked controls from
    # the paths whose entire dependency chain has a clear swept volume.
    controls = fit["service_checks"]
    moves = set(controls)
    for group in ("motion", "access", "passage"):
        moves.update(groups[group]["members"])
    active = {k for k in moves if k not in controls or controls[k]["path_without_assumed_skin_removal"]}
    movement = Obstacles({k: shapes[k] for k in moves})
    results = {}
    for name in groups["space"]["members"]:
        all_paths = movement.measure(shapes[name], nearest=False)
        usable = movement.measure(shapes[name], omit=moves-active)
        results[name] = {"all_probes": all_paths, "paths_without_assumed_skin_removal": usable}
    require(len(fixed) == 743 and set(results) == RELOCATION.keys(), "Missing fixed body or spare box")
    shifted = {k: shapes[k].copy() for k in RELOCATION}
    for name, obj in shifted.items():
        obj.translate(V(*RELOCATION[name]))
    scene = Obstacles({**{k: shapes[k] for k in fixed | active}, **shifted})
    for name, obj in shifted.items():
        results[name]["alternative"] = {"offset": RELOCATION[name], "bounds": list(map(mm, bounds(obj))),
                                         **scene.measure(obj, omit={name})}
    return {"tested_per_box": len(moves), "active_per_box": len(active), "installed": len(fixed),
            "boxes": results}


def run(output):
    model = CAD/MODEL
    params = read(INPUT/"readback.json")
    fit = read(INPUT/"fit.json")
    require(digest(model) == params["fcstd_sha256"] and digest(INPUT/"fit.json") == params["fit_sha256"],
            "Stale readback")
    parts, groups = archive_parts(model)
    doc = App.openDocument(str(model))
    try:
        shapes = {k: doc.getObject(k).Shape for k in parts}
        touching = list(fit["peer_checks"]["touching"])
        for key, row in fit["shell_checks"].items():
            for other in row["trial"]["touching"]:
                name = candidate(other) if candidate(other) in parts else other
                touching.append([key, name])
        data = {"model": digest(model), "fit": params["fit_sha256"], "occ": Part.OCC_VERSION,
                "freecad": App.Version()[:3], "length_threshold_mm": EPS_LENGTH,
                "volume_threshold_mm3": EPS_VOLUME, "clip_pad_mm": CLIP_PAD,
                "installed_recheck": recheck_contacts(shapes, touching),
                "sockets": socket_witnesses(shapes),
                "spare_access": access_space(shapes, groups, fit, installed_names(parts)),
                "joints": shell_changes(shapes, groups, fit)}
        save(output, data)
    finally:
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
