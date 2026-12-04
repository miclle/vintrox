"""Screen mirrored rear edge trims on saved handle arms and cuffs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('meshes', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--shift', type=float, default=5)
    args = parser.parse_args()
    model = args.output / 'candidate.FCStd'
    headless = args.output / 'headless.FCStd'
    args.output.mkdir()
    meshes = json.loads(args.meshes.read_text())
    assert meshes['fcstd_sha256'] == digest(args.base)
    doc = App.openDocument(str(args.base.resolve()))
    originals, contacts = {}, []
    try:
        for side, x in (('Left', -130), ('Right', 101)):
            yz = [(187-args.shift, 322), (197-args.shift, 275), (220, 275), (220, 322)]
            wire = Part.makePolygon([App.Vector(x, y, z) for y, z in yz + yz[:1]])
            cutter = Part.Face(wire).extrude(App.Vector(29, 0, 0))
            arm, inset, cuff = (prefix + side for prefix in
                                ('HandleArm', 'HandleInset', 'HandleGripCuff'))
            for name in (arm, inset, cuff):
                obj = doc.getObject(name)
                originals[name] = obj.Shape.copy()
                obj.Shape = obj.Shape.cut(cutter).removeSplitter()
            contacts += [(arm, 'HandleGrip'), (arm, cuff), (arm, inset),
                         (arm, 'SideClosure' + side), (cuff, 'HandleGrip'),
                         *((inset, f'HandleMark{side}{i}') for i in range(3))]
        baseline_contacts = {}
        for first, second in contacts:
            a = originals[first]
            b = originals.get(second) or doc.getObject(second).Shape
            baseline_contacts[first, second] = (a.distToShape(b)[0], a.common(b).Volume)
        doc.recompute()
        doc.saveAs(str(headless.resolve()))
    finally:
        App.closeDocument(doc.Name)
    preserve_unmodified_breps(args.base, headless, set(originals))
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(headless), '--appearance', str(args.base),
                    '--output', str(model), '--report', str(args.output/'display.json')], check=True)
    doc = App.openDocument(str(model.resolve()))
    try:
        parts = []
        for name, before in originals.items():
            after = doc.getObject(name).Shape
            assert after.isValid() and after.isClosed() and len(after.Solids) == len(before.Solids)
            errors = Counter(advanced_errors(after)) - Counter(advanced_errors(before))
            parts.append(dict(name=name, removed_mm3=before.Volume - after.Volume,
                              new_advanced_errors=dict(errors)))
        joints = []
        for (first, second), (baseline_gap, baseline_overlap) in baseline_contacts.items():
            a, b = (doc.getObject(name).Shape for name in (first, second))
            joints.append(dict(objects=[first, second], baseline_gap_mm=baseline_gap,
                               gap_mm=a.distToShape(b)[0], baseline_overlap_mm3=baseline_overlap,
                               overlap_mm3=a.common(b).Volume))
        for item in meshes['objects']:
            if item['name'] in originals:
                vertices, faces = doc.getObject(item['name']).Shape.tessellate(.12)
                item.update(vertices=[list(vertex) for vertex in vertices], faces=faces)
    finally:
        App.closeDocument(doc.Name)
    meshes['fcstd_sha256'] = digest(model)
    (args.output/'meshes.json').write_text(json.dumps(meshes, separators=(',', ':')))
    result = dict(fcstd_sha256=digest(model), baseline_fcstd_sha256=digest(args.base),
                  cut_shift_mm=args.shift, parts=parts, joints=joints)
    (args.output/'candidate-check.json').write_text(json.dumps(result, indent=2) + '\n')
    print(result['parts'])


if __name__ == '__main__':
    main()
