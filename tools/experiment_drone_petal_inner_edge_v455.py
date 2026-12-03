"""Build an isolated v455 nozzle inner-edge window candidate.

The candidate is derived from the saved v455 FCStd and changes only the twelve
visible leaf solids and their twelve saved inset solids. It is a study package
until fixed-camera comparison selects it.
"""
import argparse
import hashlib
import json
from pathlib import Path

import FreeCAD as App

from experiment_drone_petal_recess import petal_recess_parts
from experiment_drone_rear_cavity import signature


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for name in ("base-model", "base-meshes", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--variant", choices=("a", "b"), default="b")
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        raise ValueError("Use an empty output directory")
    base_hash = digest(args.base_model)
    mesh = json.loads(args.base_meshes.read_text())
    if mesh["fcstd_sha256"] != base_hash:
        raise ValueError("Baseline model and mesh archive do not match")
    doc = App.openDocument(str(args.base_model))
    original = {obj.Name: signature(obj.Shape) for obj in doc.Objects
                if hasattr(obj, "Shape") and not obj.Shape.isNull()}
    axis = App.Vector(0, .574, -.819)
    axis.normalize()
    placement = App.Placement(App.Vector(0, 180, 173),
                              App.Rotation(App.Vector(0, 0, 1), axis))
    changed = []
    for index in range(12):
        for name, shape in petal_recess_parts(index, args.variant).items():
            shape.Placement = placement.multiply(shape.Placement)
            shape.check(True)
            if not shape.isValid() or not shape.isClosed() or len(shape.Solids) != 1:
                raise ValueError("Invalid candidate solid " + name)
            doc.getObject(name).Shape = shape
            item = next(item for item in mesh["objects"] if item["name"] == name)
            vertices, faces = shape.tessellate(.12)
            item["vertices"] = [list(vertex) for vertex in vertices]
            item["faces"] = faces
            changed.append(name)
    args.output.mkdir(parents=True, exist_ok=True)
    model = args.output / "candidate.FCStd"
    doc.recompute()
    doc.saveAs(str(model))
    App.closeDocument(doc.Name)
    saved = App.openDocument(str(model))
    try:
        preserved = []
        for name, old_signature in original.items():
            if name not in changed:
                if signature(saved.getObject(name).Shape) != old_signature:
                    raise ValueError("Preserved geometry changed " + name)
                preserved.append(name)
        parts = []
        contacts = []
        for name in changed:
            shape = saved.getObject(name).Shape
            shape.check(True)
            parts.append({"name": name, "valid": shape.isValid(),
                          "closed": shape.isClosed(), "solids": len(shape.Solids)})
        for index in range(12):
            leaf = saved.getObject(f"NozzlePetal{index}").Shape
            inset = saved.getObject(f"NozzlePetalInset{index}").Shape
            contacts.append({"objects": [f"NozzlePetal{index}", f"NozzlePetalInset{index}"],
                             "gap_mm": leaf.distToShape(inset)[0],
                             "overlap_mm3": leaf.common(inset).Volume})
        if not all(item["gap_mm"] < 1e-6 and item["overlap_mm3"] > .01
                   for item in contacts):
            raise ValueError("Inset contact check failed")
    finally:
        App.closeDocument(saved.Name)
    mesh["fcstd_sha256"] = digest(model)
    (args.output / "meshes.json").write_text(json.dumps(mesh), encoding="utf-8")
    report = {
        "revision": "v476-petal-inner-window-b-study",
        "status": "exploratory candidate, v455 retained pending three-group comparison",
        "baseline_fcstd_sha256": base_hash,
        "fcstd_sha256": mesh["fcstd_sha256"],
        "generator_sha256": digest(Path(__file__).with_name("experiment_drone_petal_recess.py")),
        "script_sha256": digest(Path(__file__)),
        "variant": args.variant,
        "changed_objects": changed,
        "parts": parts,
        "inset_contacts": contacts,
        "preserved_object_count": len(preserved),
        "preserved_objects": preserved,
        "limitations": [
            "Inner window dimensions are appearance hypotheses.",
            "The saved screen remains planar and the reference surface may be curved.",
            "This geometry check does not establish silhouette, manufacturing, or physical acceptance."
        ]
    }
    (args.output / "candidate-check.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"model": str(model), "fcstd_sha256": mesh["fcstd_sha256"],
                      "changed_objects": len(changed), "preserved_objects": len(preserved)}))


if __name__ == "__main__":
    main()
