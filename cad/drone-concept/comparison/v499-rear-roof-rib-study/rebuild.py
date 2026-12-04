"""Lower the top of the rear roof rib and verify its saved mounting contact."""
from pathlib import Path
import json
import subprocess
import sys
import FreeCAD as App
import Part
from experiment_drone_petal_axial import advanced_errors, digest
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps

base, mesh_path, output = map(Path, sys.argv[1:])
mesh = json.loads(mesh_path.read_text())
assert mesh['fcstd_sha256'] == digest(base)
output.mkdir()
name = 'RoofRaisedRib1'
doc = App.openDocument(str(base.resolve()))
raw = output/'headless.FCStd'
try:
    rib = doc.getObject(name)
    original = rib.Shape.copy()
    bounds = original.optimalBoundingBox(False, False)
    drop = 1.2
    top = bounds.ZMax - drop
    cutter = Part.makeBox(bounds.XLength+2, bounds.YLength+2, drop+2,
                          App.Vector(bounds.XMin-1, bounds.YMin-1, top))
    rib.Shape = original.cut(cutter).removeSplitter()
    doc.recompute()
    doc.saveAs(str(raw.resolve()))
finally:
    App.closeDocument(doc.Name)
preserve_unmodified_breps(base, raw, {name})
model = output/'candidate.FCStd'
subprocess.run([sys.executable, 'tools/restore_candidate_display.py', '--model', str(raw),
                '--appearance', str(base), '--output', str(model),
                '--report', str(output/'display.json')], check=True)
doc = App.openDocument(str(model.resolve()))
try:
    shape = doc.getObject(name).Shape
    assert shape.isValid() and shape.isClosed() and len(shape.Solids) == 1
    assert not advanced_errors(shape), advanced_errors(shape)
    deck = doc.getObject('RoofAccessPanel').Shape
    overlap = [item.common(deck).Volume for item in (original, shape)]
    assert abs(overlap[0]-overlap[1]) < 1e-4 and overlap[1] > 0
    vertices, faces = shape.tessellate(.12)
    item = next(item for item in mesh['objects'] if item['name'] == name)
    item.update(vertices=[list(v) for v in vertices], faces=faces)
finally:
    App.closeDocument(doc.Name)
mesh['fcstd_sha256'] = digest(model)
(output/'meshes.json').write_text(json.dumps(mesh,separators=(',',':')))
(output/'candidate-check.json').write_text(json.dumps(dict(fcstd_sha256=digest(model),
    baseline_fcstd_sha256=digest(base), changed_objects=[name], top_drop_mm=drop,
    deck_overlaps_mm3=overlap, saved_valid_closed_solids=1),indent=2)+'\n')
