"""Rebuild a saved left loop with root-anchored X and optional Z scaling."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part
from experiment_drone_petal_axial import advanced_errors, digest
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps

parser = argparse.ArgumentParser()
parser.add_argument('base', type=Path)
parser.add_argument('mesh', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--lift-mm', type=float, default=0)
args = parser.parse_args()
args.output.mkdir()
name = 'UnderbodyLoop0'
base_hash = digest(args.base)
mesh = json.loads(args.mesh.read_text())
assert mesh['fcstd_sha256'] == base_hash
fixed_x = -44.5
fixed_z = 57.0
matrix = App.Matrix()
matrix.A11 = args.scale
matrix.A14 = fixed_x * (1 - args.scale)
matrix.A33 = 1 - args.lift_mm / fixed_z
matrix.A34 = fixed_z * (1 - matrix.A33)

doc = App.openDocument(str(args.base.resolve()))
model = args.output/'headless.FCStd'
try:
    original = doc.getObject(name).Shape.copy()
    doc.getObject(name).Shape = original.transformGeometry(matrix)
    doc.recompute()
    doc.saveAs(str(model.resolve()))
finally:
    App.closeDocument(doc.Name)

preserve_unmodified_breps(args.base, model, {name})
display_model = args.output/'candidate.FCStd'
subprocess.run([sys.executable, 'tools/restore_candidate_display.py', '--model', str(model),
                '--appearance', str(args.base), '--output', str(display_model),
                '--report', str(args.output/'display.json')], check=True)

saved = App.openDocument(str(display_model.resolve()))
try:
    shape = saved.getObject(name).Shape
    assert shape.isValid() and shape.isClosed() and len(shape.Solids) == 1
    assert not advanced_errors(shape)
    contacts = {}
    for obj in saved.Objects:
        if not obj.Name.startswith(('ClosedBellyPan', 'BottomChassis', 'LowerPod', 'Support', 'CentralSupport', 'UnderbodyLoop1')):
            continue
        if not hasattr(obj, 'Shape'):
            continue
        neighbor = obj.Shape
        if not (neighbor.BoundBox.intersect(original.BoundBox) or neighbor.BoundBox.intersect(shape.BoundBox)):
            continue
        previous, current = original.common(neighbor).Volume, shape.common(neighbor).Volume
        contacts[obj.Name] = [previous, current]
        if obj.Name == 'ClosedBellyPan':
            for y in (72.8, 126.6):
                assert shape.common(Part.makeSphere(3, App.Vector(fixed_x,y,fixed_z))).common(neighbor).Volume > 0
        else:
            assert current <= previous + 1e-6, (obj.Name, previous, current)
    assert contacts['ClosedBellyPan'][1] > 0
    vertices, faces = shape.tessellate(.12)
    item = next(row for row in mesh['objects'] if row['name'] == name)
    item.update(vertices=[list(vertex) for vertex in vertices], faces=faces)
finally:
    App.closeDocument(saved.Name)

fcstd_hash = digest(display_model)
mesh['fcstd_sha256'] = fcstd_hash
(args.output/'meshes.json').write_text(json.dumps(mesh, separators=(',', ':')))
report = dict(fcstd_sha256=fcstd_hash, baseline_fcstd_sha256=base_hash, changed_objects=[name],
              width_scale=args.scale, bottom_lift_mm=args.lift_mm, anchor_x_mm=fixed_x,
              anchor_z_mm=fixed_z, contacts_mm3=contacts,
              saved_valid_closed_solids=1, advanced_check_errors=[])
(args.output/'candidate-check.json').write_text(json.dumps(report, indent=2)+'\n')
