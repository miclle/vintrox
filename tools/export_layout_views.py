"""Tessellate the saved assembly and cut genuine plane/solid sections in FreeCAD."""

import FreeCAD as App
import Part

import argparse
from pathlib import Path

import numpy as np

from layout_catalog import MODEL, candidate
from layout_geometry import CAD, INPUT, V, WOOFER, bounds, digest, read, save
from verify_layout import archive_parts

# axis, section position, in-plane axes, in-plane clipping rectangle
PLANES = {
    "centre": (0, 0, (1, 2), (-200, 0, 300, 405)),
    "plan": (2, 150, (0, 1), (-160, -44, 160, 282)),
    "upper": (2, 188, (0, 1), (-160, -44, 160, 282)),
    "cross": (1, 125, (0, 2), (-164, 35, 164, 302)),
    "mouth": (2, 268.9, (0, 1), (-76, 60, 76, 100)),
}


def cover_motions(doc, parts):
    fit, covers = read(INPUT/"fit.json"), read(INPUT/"access.json")["covers"]
    axis, = [f.Surface.Axis for f in doc.getObject(WOOFER).Shape.Faces
             if isinstance(f.Surface, Part.Cylinder)]
    if axis.z >= 0 or axis.y <= 0:
        raise ValueError("Expected outward, downward nozzle axis")
    motions = {}
    for name, delta in (("Window", [0, -covers["front_travel"], 0]),
                        ("Hatch", [0, 0, covers["slot_travel"]]),
                        ("Nozzle", list(axis*covers["nozzle_travel"]))):
        action = "Remove"+name
        trial = fit["service_checks"][action]
        keys = [candidate(k) if candidate(k) in parts else k for k in trial["moving"]]
        if trial["release"] or any(k not in parts for k in keys):
            raise ValueError(f"Incomplete service group {action}")
        motions[name.lower()] = {"action": action, "delta_mm": delta, "moving": sorted(keys)}
    return motions


def plane_at(axis, position, axes, window):
    i, j = axes
    lo, bottom, hi, top = window
    pts = []
    for u, v in ((lo, bottom), (hi, bottom), (hi, top), (lo, top), (lo, bottom)):
        point = [0, 0, 0]
        point[axis], point[i], point[j] = position, u, v
        pts.append(V(*point))
    return Part.Face(Part.makePolygon(pts))


def cut(plane, shape, axes):
    a, b = axes
    out = []
    for solid in shape.Solids:
        result = solid.common(plane)
        for face in result.Faces:
            if face.Area < 1e-6:
                continue
            contours = [face.OuterWire] + [w for w in face.Wires if not w.isSame(face.OuterWire)]
            polygons = []
            for wire in contours:
                path = wire.discretize(Deflection=.025)
                if not wire.isClosed() or (path[0]-path[-1]).Length > .05:
                    raise ValueError("Open section contour")
                polygons.append([[round(p[a], 4), round(p[b], 4)] for p in path])
            out.append(polygons)
    return out


def extract(path, out):
    parts, _ = archive_parts(path)
    doc = App.openDocument(str(path))
    motions = cover_motions(doc, parts)
    cuts = {name: plane_at(*values) for name, values in PLANES.items()}
    sections = {name: {} for name in cuts}
    meshes, catalog = {}, {}
    for key, part in parts.items():
        group = part["group"]
        obj = doc.getObject(key)
        shape = obj.Shape
        bb = bounds(shape)
        for name, (axis, pos, axes, window) in PLANES.items():
            if not (bb[axis]-.00001 < pos < bb[axis+3]+.00001):
                continue
            if any(bb[k] > window[2+i] or bb[k+3] < window[i] for i, k in enumerate(axes)):
                continue
            profiles = cut(cuts[name], shape, axes)
            if profiles:
                sections[name][key] = profiles
        vertices, triangles = shape.tessellate(.09)
        if not vertices or not triangles:
            raise ValueError(f"No triangles for {key}")
        meshes[key+"_v"] = np.array([tuple(p) for p in vertices], dtype="float32")
        meshes[key+"_t"] = np.array(triangles, dtype="int32")
        catalog[key] = {**part, "bounds": list(bb), "finish": getattr(obj, "RenderMaterial", "paint"),
                        "triangles": len(triangles)}
    App.closeDocument(doc.Name)
    np.savez(out/"layout.npz", **meshes)
    save(out/"sections.json", {"planes": PLANES, "sections": sections, "source": digest(path)})
    save(out/"views.json", {"model": digest(path), "parts": catalog, "motions": motions})
    print("Exported", len(catalog), "saved objects and", {k: len(v) for k, v in sections.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--model", type=Path, default=CAD/MODEL)
    args = parser.parse_args()
    args.out.mkdir()
    extract(args.model.resolve(), args.out)
