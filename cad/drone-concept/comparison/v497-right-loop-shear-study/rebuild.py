"""Shear the right underbody loop in Y while fixing its two root centres."""
from pathlib import Path
import json
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_petal_axial import advanced_errors, digest
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps

source, base, mesh_path, output = map(Path, sys.argv[1:5])
shift = float(sys.argv[5])
mesh = json.loads(mesh_path.read_text())
assert mesh['fcstd_sha256'] == digest(base)
output.mkdir()
name = 'UnderbodyLoop1'
source_doc = App.openDocument(str(source.resolve()))
source_shape = source_doc.getObject(name).Shape.copy()
App.closeDocument(source_doc.Name)
doc = App.openDocument(str(base.resolve()))
headless = output/'headless.FCStd'
try:
    obj = doc.getObject(name)
    original = obj.Shape.copy()
    matrix = App.Matrix()
    matrix.A11 = .86
    matrix.A14 = 44.5 * (1 - .86)
    matrix.A23 = -shift / 57
    matrix.A24 = shift
    obj.Shape = source_shape.transformGeometry(matrix)
    doc.recompute()
    doc.saveAs(str(headless.resolve()))
finally:
    App.closeDocument(doc.Name)

preserve_unmodified_breps(base, headless, {name})
model = output/'candidate.FCStd'
subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                '--model', str(headless), '--appearance', str(base),
                '--output', str(model), '--report', str(output/'display.json')], check=True)
doc = App.openDocument(str(model.resolve()))
try:
    shape = doc.getObject(name).Shape
    assert shape.isValid() and shape.isClosed() and len(shape.Solids) == 1
    assert not advanced_errors(shape), advanced_errors(shape)
    belly = doc.getObject('ClosedBellyPan').Shape
    root_volumes = [shape.common(Part.makeSphere(3, App.Vector(44.5,y,57))).common(belly).Volume
                    for y in (72.8,126.6)]
    assert min(root_volumes) > 0
    contacts = []
    for obj in doc.Objects:
        if not obj.Name.startswith(('Support','CentralSupport','LowerPod','BottomChassis')):
            continue
        other = obj.Shape
        if not (other.BoundBox.intersect(original.BoundBox) or other.BoundBox.intersect(shape.BoundBox)):
            continue
        before, after = original.common(other).Volume, shape.common(other).Volume
        contacts.append(dict(name=obj.Name, before_mm3=before, after_mm3=after))
        assert after <= before + 1e-6, contacts[-1]
    vertices, faces = shape.tessellate(.12)
    item = next(o for o in mesh['objects'] if o['name'] == name)
    item.update(vertices=[list(v) for v in vertices], faces=faces)
finally:
    App.closeDocument(doc.Name)

mesh['fcstd_sha256'] = digest(model)
(output/'meshes.json').write_text(json.dumps(mesh,separators=(',',':')))
(output/'candidate-check.json').write_text(json.dumps(dict(fcstd_sha256=digest(model),
    baseline_fcstd_sha256=digest(base), source_fcstd_sha256=digest(source),
    shifted_y_at_z0_mm=shift, fixed_z_mm=57, width_scale=.86,
    changed_objects=[name], root_overlap_mm3=root_volumes, neighbor_overlaps=contacts,
    valid_closed_single_solid=True, advanced_errors=[]),indent=2)+'\n')
