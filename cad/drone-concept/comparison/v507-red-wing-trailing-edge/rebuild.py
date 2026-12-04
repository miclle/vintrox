"""Screen a local inset of the red wing trailing edge."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest

# World-space sections of the saved edge, with the displacement tapered to zero.
SECTIONS = [
    (195, 188, 0), (210, 203.614, 0), (220, 212.232, .1),
    (230, 219.693, .3), (240, 227.588, .7), (250, 235.526, .9),
    (260, 243.884, 1), (270, 251.891, 1), (280, 258.968, 1),
    (290, 264.978, .95), (300, 270.170, .6), (310, 274.417, .2),
    (315, 275.470, 0), (330, 275, 0),
]
PARTS = ('WingEdgeLeft', 'WingInnerPaintLeft', 'WingFoldFacetLeft',
         'WingStripeLeft0', 'WingStripeLeft1')


def planarize(shape, thickness):
    """Use the saved cap wire to rebuild the originally planar sheet."""
    cap = max((face for face in shape.Faces if face.Area > 10000),
              key=lambda face: face.CenterOfMass.x)
    a, b, c = [vertex.Point for vertex in cap.Vertexes]
    normal = (b - a).cross(c - a)
    normal.normalize()
    edges = []
    for edge in cap.OuterWire.OrderedEdges:
        curve = edge.Curve
        if curve.Degree == 1:
            edge = Part.makeLine(edge.valueAt(edge.FirstParameter), edge.valueAt(edge.LastParameter))
        else:
            curve.segment(edge.FirstParameter,edge.LastParameter)
            for index, pole in enumerate(curve.getPoles(), 1):
                curve.setPole(index,pole - (pole - a).dot(normal) * normal)
            edge = curve.toShape()
        edges.append(edge)
    return Part.Face(Part.Wire(edges)).extrude(App.Vector(-thickness, 0, 0))


def build_cutter(inset):
    x = -160
    wire_points = [App.Vector(x, y - inset * weight if weight else y + 1, z)
                   for z, y, weight in SECTIONS]
    boundary = Part.BSplineCurve()
    boundary.interpolate(wire_points)
    first, last = wire_points[0], wire_points[-1]
    tail_bottom = App.Vector(x, 310, first.z)
    tail_top = App.Vector(x, 310, last.z)
    wire = Part.Wire([boundary.toShape(), Part.makeLine(last, tail_top),
                      Part.makeLine(tail_top, tail_bottom), Part.makeLine(tail_bottom, first)])
    return Part.Face(wire).extrude(App.Vector(45, 0, 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--inset', type=float, default=.75, choices=(.75, 2, 4))
    parser.add_argument('--direct-cut', action='store_true', help='Reproduce the rejected trim trials')
    args = parser.parse_args()
    args.output.mkdir()
    raw = args.output / 'headless.FCStd'
    saved_path = args.output / 'candidate.FCStd'
    cutter = build_cutter(args.inset)
    base = App.openDocument(str(args.base.resolve()))
    changed = []
    try:
        thicknesses = {'WingEdgeLeft': .817, 'WingInnerPaintLeft': .817 * .6}
        for name in PARTS:
            obj = base.getObject(name)
            before = obj.Shape
            profile = before
            if name in thicknesses and not args.direct_cut:
                profile = planarize(before, thicknesses[name])
            after = profile.cut(cutter)
            if abs(before.Volume - after.Volume) > 1e-4:
                obj.Shape = after
                changed.append(name)
        if not changed:
            raise ValueError('Cutter leaves all target parts unchanged')
        base.recompute()
        base.saveAs(str(raw.resolve()))
    finally:
        App.closeDocument(base.Name)
    preserve_unmodified_breps(args.base, raw, set(changed))
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(raw), '--appearance', str(args.base),
                    '--output', str(saved_path), '--report', str(args.output/'display.json')],
                   check=True)
    base = App.openDocument(str(args.base.resolve()))
    candidate = App.openDocument(str(saved_path.resolve()))
    checks = []
    try:
        neighbor_names = [obj.Name for obj in base.Objects
                          if obj.Name.endswith('Left') and obj.Name.startswith('Wing')]
        neighbor_names.extend(('WingStripeLeft0', 'WingStripeLeft1'))
        for name in changed:
            old = base.getObject(name).Shape
            shape = candidate.getObject(name).Shape
            if not shape.isValid() or not all(solid.isClosed() for solid in shape.Solids):
                raise ValueError(f'Invalid saved wing geometry: {name}')
            joints = []
            for peer in neighbor_names:
                if peer == name:
                    continue
                old_gap = old.distToShape(base.getObject(peer).Shape)[0]
                if old_gap > .01:
                    continue
                gap = shape.distToShape(candidate.getObject(peer).Shape)[0]
                joints.append(dict(peer=peer, baseline_gap_mm=old_gap, gap_mm=gap))
            checks.append(dict(name=name, baseline_solids=len(old.Solids), solids=len(shape.Solids),
                               removed_mm3=old.Volume-shape.Volume, joints=joints,
                               baseline_errors=advanced_errors(old), errors=advanced_errors(shape)))
    finally:
        App.closeDocument(candidate.Name)
        App.closeDocument(base.Name)
    report = dict(fcstd_sha256=digest(saved_path), baseline_fcstd_sha256=digest(args.base),
                  inset_mm=args.inset, sections_z_y_weight=SECTIONS, parts=checks)
    (args.output/'candidate-check.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
