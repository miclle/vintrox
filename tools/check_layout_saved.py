"""Rebuild expected solids, compare the saved assembly, then measure the reopened shapes."""

import FreeCAD as App

import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path

from layout_catalog import MODEL, STEP, candidate, exchange, membership
from layout_geometry import INPUT, SOURCE, bounds, digest, read, save, source_model, valid
from study_layout import FILES, design, load_inputs, measure


def advanced(shape):
    try:
        shape.check(True)
    except ValueError as exc:
        issues = Counter(line.strip() for line in str(exc).splitlines() if line.startswith("Error in "))
        if not issues:
            raise
        return issues
    return Counter()


def compare(name, expected, actual, stats):
    valid(name, actual)
    if len(expected.Faces) != len(actual.Faces) or len(expected.Solids) != len(actual.Solids):
        raise ValueError(f"Changed native topology in {name}")
    for old, new in zip(expected.Solids, actual.Solids, strict=True):
        v = abs(old.Volume-new.Volume)/old.Volume
        b = max(abs(i-j) for i, j in zip(bounds(old), bounds(new), strict=True))
        c = (old.CenterOfMass-new.CenterOfMass).Length
        stats["max_relative_volume_delta"] = max(v, stats["max_relative_volume_delta"])
        stats["max_bounds_delta_mm"] = max(b, stats["max_bounds_delta_mm"])
        stats["max_center_delta_mm"] = max(c, stats["max_center_delta_mm"])
        if v > 1e-6 or b > 1e-5 or c > 1e-5:
            raise ValueError(f"Changed shape {name}: relative volume {v}, bounds {b}, centre {c}")
        stats["checked_solids"] += 1


def verify_geometry(original, layout, saved, work):
    info = read(work/"build.json")
    gui = read(work/"native.json")
    if info["groups"] != membership(original, layout) or info["exchange"] != exchange(layout):
        raise ValueError("Wrong groups or STEP export selection")
    if (digest(work/STEP) != gui["step"]["step_sha256"]
            or digest(work/MODEL) != info["fcstd_sha256"] or gui["fcstd_sha256"] != info["fcstd_sha256"]):
        raise ValueError("Wrong native or exchange file")
    derived = {n: item.shape for n, item in layout.items.items() if n not in original}
    swaps = {candidate(n): n for n in layout.changes}
    expected = {**original, **derived, **{n: layout.changes[k] for n, k in swaps.items()}}
    if saved.keys() != expected.keys():
        raise ValueError(f"Part list differs {saved.keys() ^ expected.keys()}")
    stats = {"source_sha256": digest(SOURCE), "fcstd_sha256": digest(work/MODEL),
             "original_parts": len(original), "new_parts": len(derived), "local_candidates": len(swaps),
             "checked_solids": 0, "max_relative_volume_delta": 0, "max_bounds_delta_mm": 0,
             "max_center_delta_mm": 0, "bop_diagnostics": {}, "new_bop_failures": []}
    for name, obj in expected.items():
        compare(name, obj, saved[name], stats)
        if name in original:
            continue
        old = advanced(original[swaps[name]]) if swaps.get(name) in original else Counter()
        new = advanced(saved[name])
        if old or new:
            stats["bop_diagnostics"][name] = {"source": old, "saved": new}
        if new-old:
            stats["new_bop_failures"].append(name)
    stats["support_shafts"] = sorted(n for n in original if n.startswith("SupportShaft"))
    stats["installed_solids"] = sum(len(saved[n].Solids) for n in layout.installed())
    stats["exchange_solids"] = sum(len(saved[n].Solids) for n in exchange(layout))
    if gui["step"]["solids"] != stats["exchange_solids"] or len(stats["support_shafts"]) != 4:
        raise ValueError("Missing exchange solids or supports")
    return stats


def run(work, inputs):
    p = load_inputs(inputs)
    hashes = {k: digest(inputs/(k+".json")) for k in FILES}
    if read(work/"build.json")["input_sha256"] != hashes:
        raise ValueError("Inputs changed after native build")
    baseline, original = source_model(p["interfaces"])
    layout = design(original, p)
    doc = App.openDocument(str(work/MODEL))
    saved = {o.Name: o.Shape for o in doc.Objects if o.isDerivedFrom("Part::Feature") and not o.Shape.isNull()}
    stats = verify_geometry(original, layout, saved, work)
    print("Readback", stats["checked_solids"], "solids. New BOP failures:",
          stats["new_bop_failures"], flush=True)
    # Re-run all static and motion checks on the geometry that was actually saved.
    layout.changes = {n: saved[candidate(n)] for n in layout.changes}
    layout.items = {n: replace(item, shape=saved[n]) for n, item in layout.items.items()}
    shell = {n: saved[n] for n in original}
    result = measure(shell, layout)
    result["inputs_sha256"] = hashes
    save(work/"fit.json", result)
    stats["fit_sha256"] = digest(work/"fit.json")
    App.closeDocument(doc.Name)
    App.closeDocument(baseline.Name)
    if stats["fcstd_sha256"] != digest(work/MODEL) or stats["source_sha256"] != digest(SOURCE):
        raise ValueError("Readback modified a native document")
    save(work/"readback.json", stats)
    if stats["new_bop_failures"]:
        raise ValueError("New advanced diagnostics. See readback.json.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--inputs", type=Path, default=INPUT)
    args = parser.parse_args()
    run(args.work.resolve(), args.inputs)
