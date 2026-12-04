"""Screen a mirrored waisted hub neck using the saved Drone geometry."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def make_neck(side: int, radius: float) -> Part.Shape:
    """Keep the two mounting shoulders and turn down the exposed middle."""
    origin = App.Vector(side * 107, 126, 151)
    axis = App.Vector(side, 0, 0)
    profile = [(0, 0), (0, 27), (9, 27), (15, radius),
               (24, radius), (28, 27), (30, 27), (30, 0), (0, 0)]
    wire = Part.makePolygon([origin + App.Vector(side * x, r, 0) for x, r in profile])
    return Part.Face(wire).revolve(origin, axis, 360).removeSplitter()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--radius', type=float, default=24, choices=(22, 24))
    args = parser.parse_args()
    args.output.mkdir()
    headless = args.output / 'headless.FCStd'
    candidate = args.output / 'candidate.FCStd'
    doc = App.openDocument(str(args.base.resolve()))
    names = {'SpeakerHubNeckLeft': -1, 'SpeakerHubNeckRight': 1}
    try:
        for name, side in names.items():
            previous = doc.getObject(name).Shape
            expected = Part.makeCylinder(27, 30, App.Vector(side * 107, 126, 151),
                                         App.Vector(side, 0, 0))
            if previous.cut(expected).Volume + expected.cut(previous).Volume > 1e-5:
                raise ValueError(f'Unexpected baseline axial geometry for {name}')
            doc.getObject(name).Shape = make_neck(side, args.radius)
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
        for name, side in names.items():
            before = base.getObject(name).Shape
            after = saved.getObject(name).Shape
            if (not after.isValid() or not after.isClosed()
                    or len(after.Solids) != 1 or advanced_errors(after)):
                raise ValueError(f'Invalid saved neck: {name}')
            suffix = 'Left' if side < 0 else 'Right'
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
                if obj.Name in {f'{prefix}{suffix}' for prefix in
                                ('WingHubSeat', 'SpeakerCentre', 'SpeakerVisualCone', 'WingEdge')}:
                    if overlap <= 0 or gap > 1e-6:
                        raise ValueError(f'Disconnected {name} from {obj.Name}')
                joints.append(dict(object=obj.Name, baseline_gap_mm=old_gap,
                                   gap_mm=gap, baseline_overlap_mm3=old_overlap,
                                   overlap_mm3=overlap))
            parts.append(dict(name=name, baseline_volume_mm3=before.Volume,
                              volume_mm3=after.Volume, valid_closed_solid=True, joints=joints))
    finally:
        App.closeDocument(saved.Name)
        App.closeDocument(base.Name)
    data = dict(fcstd_sha256=digest(candidate), baseline_fcstd_sha256=digest(args.base),
                root_and_end_radius_mm=27, waist_radius_mm=args.radius, parts=parts)
    (args.output / 'candidate-check.json').write_text(json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    main()
