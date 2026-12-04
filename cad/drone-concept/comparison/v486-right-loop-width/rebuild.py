from pathlib import Path
import json,sys
import FreeCAD as App
from experiment_drone_petal_axial import advanced_errors, digest
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps

base, output = map(Path, sys.argv[1:3])
scale = float(sys.argv[3])
output.mkdir()
doc = App.openDocument(str(base.resolve()))
name = 'UnderbodyLoop1'
original = doc.getObject(name).Shape
matrix = App.Matrix()
matrix.A11 = scale
matrix.A14 = 44.5 * (1 - scale)
shape = original.transformGeometry(matrix)
if not shape.isValid() or not shape.isClosed() or len(shape.Solids) != 1 or advanced_errors(shape):
    raise ValueError('Invalid loop geometry')
doc.getObject(name).Shape = shape
doc.recompute()
model = output/'candidate.FCStd'
doc.saveAs(str(model))
App.closeDocument(doc.Name)
preserve_unmodified_breps(base, model, {name})
old = App.openDocument(str(base.resolve()))
saved = App.openDocument(str(model))
shape = saved.getObject(name).Shape
assert shape.isValid() and shape.isClosed() and not advanced_errors(shape)
contacts = {}
for obj in old.Objects:
    if not obj.Name.startswith(('LowerPod', 'Support', 'CentralSupport', 'ClosedBellyPan')):
        continue
    neighbor = obj.Shape
    if not (neighbor.BoundBox.intersect(original.BoundBox) or neighbor.BoundBox.intersect(shape.BoundBox)):
        continue
    contacts[obj.Name] = [original.common(neighbor).Volume,shape.common(neighbor).Volume]
    if obj.Name == 'ClosedBellyPan':
        assert contacts[obj.Name][1] > 0
    else:
        assert contacts[obj.Name][1] <= contacts[obj.Name][0] + 1e-6, (obj.Name,contacts[obj.Name])
(output/'candidate-check.json').write_text(json.dumps(dict(fcstd_sha256=digest(model),baseline_fcstd_sha256=digest(base),
      changed_objects=[name],scale=scale,fixed_x_mm=44.5,contacts_mm3=contacts),indent=2)+'\n')
