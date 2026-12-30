"""OCCT geometry checks shared by the Drone interior studies. All lengths in mm."""

from dataclasses import dataclass
import hashlib
import json
from math import dist
from pathlib import Path

import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "cad"
INPUT = CAD / "layout"
SOURCE = CAD / "vintrox.FCStd"
PANEL = "ScreenPanel210x160x2"
DISC = "CDInsertionStudy_D120"
WOOFER = "WooferEnvelope_D88_Depth40"
V = App.Vector
EPS_VOLUME = 1e-5
EPS_LENGTH = 1e-5


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def mm(value):
    return round(value, 5) or 0.0


def bounds(shape):
    b = shape.optimalBoundingBox(False, False)
    return (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)


def dimensions(shape):
    b = bounds(shape)
    return [mm(b[i+3] - b[i]) for i in range(3)]


def block(x, y, z, xmax, ymax, zmax):
    if not (x < xmax and y < ymax and z < zmax):
        raise ValueError(f"Invalid box corners {(x, y, z)}, {(xmax, ymax, zmax)}")
    return Part.makeBox(xmax - x, ymax - y, zmax - z, V(x, y, z))


def box(origin, size):
    return block(*origin, *(a + b for a, b in zip(origin, size, strict=True)))


def valid(name, shape):
    if (shape.isNull() or not shape.Solids or not shape.isValid()
            or any(not s.isClosed() or s.Volume <= EPS_VOLUME for s in shape.Solids)):
        raise ValueError(f"Invalid geometry: {name}")
    return shape


def source_model(params):
    if params["units"] != "mm" or digest(SOURCE) != params["source_fcstd_sha256"]:
        raise ValueError("Unexpected units or exterior revision. Review the interface study first.")
    doc = App.openDocument(str(SOURCE))
    shapes = {o.Name: o.Shape for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull()}
    # Only the two explicitly identified construction objects are outside the exterior.
    # Test the real panel as a subject, not against itself.
    if (len(shapes) != 675 or not {"LowerPodCheek_1", "LowerPodCheek_001"} <= shapes.keys()
            or len([n for n in shapes if n.startswith("SupportShaft")]) != 4):
        raise ValueError("Incomplete source assembly")
    return doc, shapes


@dataclass(frozen=True)
class Item:
    label: str
    shape: object
    group: str
    color: str
    basis: str


def box_gap(a, b):
    return dist((0, 0, 0), [max(0, a[i] - b[i+3], b[i] - a[i+3]) for i in range(3)])


def common_volume(a, b):
    # Test volume before surface distance. A fully enclosed solid may have
    # positive surface distance and an empty boundary intersection.
    result = a.common(b)
    if result.isNull():
        return 0.0
    if not result.isValid() or result.Volume < -EPS_VOLUME:
        raise ValueError("Invalid Boolean intersection")
    return result.Volume


class Obstacles:
    """A bounding box excludes only geometrically impossible pairs."""

    def __init__(self, shapes):
        self.shapes = shapes
        self.boxes = {key: bounds(s) for key, s in shapes.items()}

    def measure(self, shape, omit=(), nearest=True):
        b = bounds(shape)
        hits, contacts = {}, []
        gap, closest = float("inf"), None
        for lower, key in sorted((box_gap(b, other), name) for name, other in self.boxes.items()
                                 if name not in omit):
            if lower > EPS_LENGTH and (not nearest or lower > gap + EPS_LENGTH):
                break
            other = self.shapes[key]
            if lower <= EPS_LENGTH:
                overlap = common_volume(shape, other)
                if overlap > EPS_VOLUME:
                    hits[key] = mm(overlap)
                    gap = 0
                    continue
            separation = shape.distToShape(other)[0]
            if separation < 0:
                raise ValueError(f"Invalid distance for {key}")
            if separation <= EPS_LENGTH:
                contacts.append(key)
            if separation < gap:
                gap, closest = separation, key
        record = {"intersections_mm3": dict(sorted(hits.items())), "touching": sorted(contacts)}
        if nearest and not hits and closest:
            record.update(nearest=closest, gap_mm=mm(gap))
        return record
