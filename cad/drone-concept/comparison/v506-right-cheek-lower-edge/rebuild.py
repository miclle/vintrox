"""Screen a right cheek lower edge using the saved Drone geometry."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def trim_lower_edge(shape: Part.Shape, extension: float) -> Part.Shape:
    """Raise the visible lower edge while retaining the upper housing."""
    cutter = Part.makeBox(100, 70, 61.8 + extension, App.Vector(60, -20, 0))
    return shape.cut(cutter).removeSplitter()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--extension', type=float, default=3, choices=(2, 3, 4))
    args = parser.parse_args()
    args.output.mkdir()
    headless = args.output / 'headless.FCStd'
    candidate = args.output / 'candidate.FCStd'
    doc = App.openDocument(str(args.base.resolve()))
    names = ('FrontCheekRight', 'FrontCheekBridgeRight')
    try:
        for name in names:
            previous = doc.getObject(name).Shape
            doc.getObject(name).Shape = trim_lower_edge(previous, args.extension)
        doc.recompute()
        doc.saveAs(str(headless.resolve()))
    finally:
        App.closeDocument(doc.Name)
    preserve_unmodified_breps(args.base, headless, set(names))
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(headless), '--appearance', str(args.base),
                    '--output', str(candidate), '--report', str(args.output / 'display.json')],
                   check=True)
    base = App.openDocument(str(args.base.resolve()))
    saved = App.openDocument(str(candidate.resolve()))
    parts = []
    try:
        for name in names:
            before = base.getObject(name).Shape
            after = saved.getObject(name).Shape
            if (not after.isValid() or not after.isClosed()
                    or len(after.Solids) != 1 or advanced_errors(after)):
                raise ValueError(f'Invalid saved cheek: {name}')
            joints = []
            for obj in base.Objects:
                if obj.Name == name or not hasattr(obj, 'Shape') or obj.Shape.isNull():
                    continue
                if not before.BoundBox.intersect(obj.Shape.BoundBox):
                    continue
                old_gap = before.distToShape(obj.Shape)[0]
                if old_gap > 1e-6:
                    continue
                solid = saved.getObject(obj.Name).Shape
                gap = after.distToShape(solid)[0]
                old_overlap = before.common(obj.Shape).Volume
                overlap = after.common(solid).Volume
                joints.append(dict(object=obj.Name, baseline_gap_mm=old_gap,
                                   gap_mm=gap, baseline_overlap_mm3=old_overlap,
                                   overlap_mm3=overlap))
            parts.append(dict(name=name, baseline_volume_mm3=before.Volume,
                              volume_mm3=after.Volume, valid_closed_solid=True, joints=joints))
    finally:
        App.closeDocument(saved.Name)
        App.closeDocument(base.Name)
    data = dict(fcstd_sha256=digest(candidate), baseline_fcstd_sha256=digest(args.base),
                lower_trim_mm=args.extension, parts=parts)
    (args.output / 'candidate-check.json').write_text(json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    main()
