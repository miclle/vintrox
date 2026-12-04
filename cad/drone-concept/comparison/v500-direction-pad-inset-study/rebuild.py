"""Inset the direction pad while retaining its shell mating plane."""
from pathlib import Path
import json
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_petal_axial import advanced_errors, digest
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps

base, mesh_path, out = map(Path, sys.argv[1:4])
inset = float(sys.argv[4])
mesh = json.loads(mesh_path.read_text())
assert mesh['fcstd_sha256'] == digest(base)
out.mkdir()
document = App.openDocument(str(base.resolve()))
headless = out / 'headless.FCStd'
names = [obj.Name for obj in document.Objects
         if obj.Name.startswith(('CheekDialLeft', 'CheekButtonLeft', 'CheekArrowLeft'))]
assert len(names) == 6
try:
    axis = document.getObject('CheekDialLeft').Shape.optimalBoundingBox(False, False).XMax
    baseline = {name: document.getObject(name).Shape.copy() for name in names}
    for name, shape in baseline.items():
        moved = shape.copy()
        moved.translate(App.Vector(inset, 0, 0))
        if name == 'CheekDialLeft':
            bounds = moved.optimalBoundingBox(False, False)
            trim = Part.makeBox(inset + 2, bounds.YLength + 2, bounds.ZLength + 2,
                                App.Vector(axis, bounds.YMin - 1, bounds.ZMin - 1))
            moved = moved.cut(trim).removeSplitter()
        document.getObject(name).Shape = moved
    document.recompute()
    document.saveAs(str(headless.resolve()))
finally:
    App.closeDocument(document.Name)

preserve_unmodified_breps(base, headless, set(names))
model = out / 'candidate.FCStd'
subprocess.run([sys.executable, 'tools/restore_candidate_display.py', '--model', str(headless),
                '--appearance', str(base), '--output', str(model),
                '--report', str(out / 'display.json')], check=True)
document = App.openDocument(str(model.resolve()))
try:
    parts, joints = [], []
    for name in names:
        shape = document.getObject(name).Shape
        errors = advanced_errors(shape)
        assert shape.isValid() and shape.isClosed() and len(shape.Solids) == 1
        assert errors == advanced_errors(baseline[name]), (name, errors)
        target = 'FrontCheekLeft' if name == 'CheekDialLeft' else 'CheekDialLeft'
        other = document.getObject(target).Shape
        gap = shape.distToShape(other)[0]
        assert gap < 1e-5, (name, target, gap)
        joints.append(dict(objects=[name, target], gap_mm=gap, overlap_mm3=shape.common(other).Volume))
        parts.append(dict(name=name, valid_closed_solid=True, advanced_errors=errors))
        vertices, faces = shape.tessellate(.12)
        item = next(item for item in mesh['objects'] if item['name'] == name)
        item.update(vertices=[list(vertex) for vertex in vertices], faces=faces)
finally:
    App.closeDocument(document.Name)

mesh['fcstd_sha256'] = digest(model)
(out / 'meshes.json').write_text(json.dumps(mesh, separators=(',', ':')))
report = dict(fcstd_sha256=digest(model), baseline_fcstd_sha256=digest(base),
              inset_mm=inset, anchor_x_mm=axis, changed_objects=names, parts=parts, joints=joints)
(out / 'candidate-check.json').write_text(json.dumps(report, indent=2) + '\n')
