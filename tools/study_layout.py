"""Generate a parametric internal layout and measure it using FreeCAD's OCCT kernel."""

import FreeCAD as App
import Part

import argparse
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from layout_access import access_trials, acoustic_trials
from layout_covers import INSERTS, release_sets, skin_witnesses, split_covers
from layout_geometry import (
    EPS_LENGTH, EPS_VOLUME, INPUT, PANEL, SOURCE, WOOFER, Obstacles, block, bounds,
    box_gap, common_volume, digest, dimensions, mm, read, save, source_model, valid,
)
from layout_hardware import hardware
from layout_routes import routing
from layout_limits import limit_checks
from study_layout_interfaces import exterior, interfaces

FILES = ("interfaces", "hardware", "routes", "access")
PROBES = {"diagnosis", "motion", "access", "space", "service", "pull", "passage"}


@dataclass
class Layout:
    items: dict
    changes: dict
    wire_data: dict
    passages: dict
    moving: dict
    params: dict

    def installed(self):
        return {n: item.shape for n, item in self.items.items() if item.group not in PROBES}


def load_inputs(directory=INPUT):
    return {key: read(directory / (key+".json")) for key in FILES}


def design(source, p):
    interface_p, hw, access = p["interfaces"], p["hardware"], p["access"]
    if access["units"] != "mm":
        raise ValueError("Expected access dimensions in mm")
    items, changes, _ = interfaces(source, interface_p)
    items.update(hardware(hw, interface_p, items))
    wires, data = routing(p["routes"], hw["driver"], items)
    items.update(wires)
    changes, ports, passages = acoustic_trials(source, changes, items, access["audio_relief"])
    probes, moving = access_trials(items, access)
    split_covers(source, changes, probes, moving, access["covers"])
    items.update(ports)
    items.update(probes)
    if set(items).intersection(source) != {PANEL, WOOFER}:
        raise ValueError("Conflict between interior and exterior object names")
    for key, item in items.items():
        valid(key, item.shape)
    return Layout(items, changes, data, passages, moving, p)


def peer_checks(interior):
    hits, contacts, close = [], [], []
    boxes = {k: bounds(shape) for k, shape in interior.items()}
    for a, b in combinations(interior, 2):
        gap = box_gap(boxes[a], boxes[b])
        if gap > 3 + EPS_LENGTH:
            continue
        if gap < EPS_LENGTH:
            volume = common_volume(interior[a], interior[b])
            if volume > EPS_VOLUME:
                hits.append([a, b, mm(volume)])
                continue
        separation = interior[a].distToShape(interior[b])[0]
        if separation < 0:
            raise ValueError(f"Negative distance between {a}, {b}")
        if separation <= EPS_LENGTH:
            contacts.append([a, b])
        elif separation <= 3 + EPS_LENGTH:
            close.append([a, b, mm(separation)])
    return {"tested_pairs": len(boxes)*(len(boxes)-1)//2, "overlap_mm3": hits, "touching": contacts,
            "positive_gaps_to_3mm": sorted(close, key=lambda r: r[2])}


def access_checks(layout, shell, scene):
    prepared = release_sets(layout, shell)
    floor = min(bounds(s)[2] for k, s in shell.items() if k.startswith("SupportFoot"))
    report = {}
    for key, members in layout.moving.items():
        sweep = layout.items[key].shape
        before = scene.measure(sweep, omit=members, nearest=False)
        remove = set(prepared[key]["release"])
        if not remove <= set(scene.shapes) or remove.intersection(members):
            raise ValueError(f"Inconsistent release set for {key}")
        after = scene.measure(sweep, omit=remove.union(members))
        if after["touching"]:
            after["beyond_contacts"] = scene.measure(layout.items[key].shape,
                                                      omit=remove.union(members, after["touching"]))
        report[key] = {"moving": members, "installed": before, **prepared[key], "after_release": after,
                       "above_foot_plane_mm": mm(bounds(sweep)[2]-floor)}

    def clear_path(name):
        row = report[name]
        return (row["above_foot_plane_mm"] > 0 and not row["assumed_skin_removal"]
                and not row["after_release"]["intersections_mm3"]
                and all(clear_path(parent) for parent in row["requires"]))

    for key, row in report.items():
        row["path_without_assumed_skin_removal"] = clear_path(key)
    return report


def free_space(layout, shell, inside, static_clear):
    core = block(*layout.params["access"]["core_xyzxyz"])
    check = shell.measure(core)
    report = {"box_mm": list(map(mm, bounds(core))), "exterior": check}
    # Never add overlapping exterior layers. Union their intrusions first.
    # Interiors are pairwise disjoint in volume and were tested against the shell.
    if not static_clear:
        return report
    intrusion = [core.common(shell.shapes[name]) for name in check["intersections_mm3"]]
    if len(intrusion) > 1:
        intrusion = [valid("exterior in reference box", intrusion[0].fuse(intrusion[1:]))]
    envelope = sum(s.Volume for s in intrusion)
    amounts = {}
    for name, shape in inside.items():
        if box_gap(bounds(core), bounds(shape)) > EPS_LENGTH:
            continue
        overlap = common_volume(core, shape)
        if overlap > EPS_VOLUME:
            amounts[name] = overlap
    report.update(box_mm3=mm(core.Volume), in_box_mm3={k: mm(v) for k, v in amounts.items()},
                  exterior_union_mm3=mm(envelope), reserved_mm3=mm(sum(amounts.values())),
                  residual_mm3=mm(core.Volume-sum(amounts.values())-envelope))
    return report


def measure(source, layout):
    original = exterior(source)
    trial = {**original, **layout.changes}
    installed = layout.installed()
    shell = Obstacles(trial)
    scene = Obstacles({**trial, **installed})
    original_scene = Obstacles(original)
    peers = peer_checks(installed)
    rows = {}
    for name, s in installed.items():
        rows[name] = {"original": original_scene.measure(s, nearest=False),
                      "trial": shell.measure(s)}
    clear = not peers["overlap_mm3"] and not any(row["trial"]["intersections_mm3"] for row in rows.values())
    print("Static checks completed. Clear of positive overlap:", clear, flush=True)
    other = {}
    for name, item in layout.items.items():
        if item.group in PROBES and item.group not in ("service", "pull"):
            # The drive's outer box is deliberately solid. Show the internal
            # stroke against it, and test the exterior leg separately.
            other[name] = scene.measure(item.shape)
            if other[name]["touching"]:
                other[name]["beyond_contacts"] = scene.measure(item.shape, omit=other[name]["touching"])
            if item.group == "space":
                other[name].update(size=dimensions(item.shape), volume_mm3=mm(item.shape.Volume))
    return {
        "source_sha256": digest(SOURCE), "freecad": App.Version()[:3], "occ": Part.OCC_VERSION,
        "changed_shell_parts": sorted(set(layout.changes)-INSERTS.keys()),
        "inserts": {k: v[0] for k, v in INSERTS.items()}, "skin_witnesses": skin_witnesses(source),
        "outer_shapes": {"original": len(original), "trial": len(trial)}, "static_subjects": len(installed),
        "shell_pairs": {"original": len(rows)*len(original), "trial": len(rows)*len(trial)},
        "installed_clear_of_positive_overlap": clear,
        "shell_checks": rows, "peer_checks": peers, "routes": layout.wire_data,
        "audio": layout.passages, "probe_checks": other,
        "plug_pair_gap_mm": mm(layout.items["PlugL"].shape.distToShape(layout.items["PlugR"].shape)[0]),
        "service_checks": access_checks(layout, trial, scene),
        "reference_volume": free_space(layout, shell, installed, clear),
        "sensitivity": limit_checks(layout, shell),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--inputs", type=Path, default=INPUT)
    args = parser.parse_args()
    p = load_inputs(args.inputs)
    doc, source = source_model(p["interfaces"])
    layout = design(source, p)
    result = measure(source, layout)
    result["inputs_sha256"] = {k: digest(args.inputs/(k+".json")) for k in FILES}
    save(args.report, result)
    App.closeDocument(doc.Name)
    print(f"Saved {args.report}")


if __name__ == "__main__":
    main()
