"""Build the symmetric lower pod rim trial from the saved v407 geometry.

Invoke main(base_model, output_directory) from FreeCAD with tools on its
Python path. The output directory must be new. Display payloads are copied
from the base FCStd and every modified solid is checked again after reopening.
"""
import json
from pathlib import Path
import sys

import FreeCAD as App
import Part

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest
import subprocess


def main(base_model, output_directory):
    base = Path(base_model).resolve()
    output = Path(output_directory).resolve()
    study = json.loads(Path(__file__).with_name("measurement.json").read_text())
    if digest(base) != study["baseline_sha256"]:
        raise ValueError("Expected the v407 baseline FCStd")
    output.mkdir(parents=True, exist_ok=False)
    spec = study["radius_and_position"]
    height = spec["local_z_mm"]
    radius = spec["major_radius_mm"]
    anchor = spec["shell_axial_anchor_mm"]
    scale = App.Matrix()
    scale.A11 = scale.A22 = radius / spec["baseline_major_radius_mm"]
    scale.A33 = (height - anchor) / (spec["baseline_local_z_mm"] - anchor)
    scale.A34 = anchor * (1 - scale.A33)

    raw = output / "raw.FCStd"
    doc = App.openDocument(str(base))
    try:
        for name in study["parts"]["parts"]:
            obj = doc.getObject(name)
            shape = obj.Shape.copy()
            frame = shape.Placement
            shape.Placement = App.Placement()
            if name.startswith("LowerPodRim"):
                rebuilt = Part.makeTorus(radius, spec["minor_radius_mm"], App.Vector(0, 0, height))
            else:
                rebuilt = shape.transformGeometry(scale)
            rebuilt.Placement = frame.multiply(rebuilt.Placement)
            obj.Shape = rebuilt
        doc.recompute()
        doc.saveAs(str(raw))
    finally:
        App.closeDocument(doc.Name)

    preserve_unmodified_breps(base, raw, set(study["parts"]["parts"]))
    result = output / "candidate.FCStd"
    restore = Path(__file__).resolve().parents[4] / "tools/restore_candidate_display.py"
    subprocess.run(["python3", str(restore), "--model", str(raw), "--appearance", str(base),
                    "--output", str(result), "--report", str(output / "display.json")], check=True)
    doc = App.openDocument(str(result))
    try:
        for name, expected in study["parts"]["parts"].items():
            shape = doc.getObject(name).Shape
            if (len(shape.Solids) != expected["solids"] or not shape.isValid()
                    or not shape.isClosed() or advanced_errors(shape) != expected["errors"]):
                raise ValueError(f"Invalid saved shape for {name}")
    finally:
        App.closeDocument(doc.Name)
    raw.unlink()
