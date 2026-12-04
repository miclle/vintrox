"""Screen a mirrored side lip section using the saved Drone geometry."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def make_lip(previous: Part.Shape, side: int, extension: float) -> Part.Shape:
    """Widen the radial section while retaining its inside radius and axial limits."""
    torus = previous.Faces[0].Surface
    axis = App.Vector(side, 0, 0)
    centre = torus.Center + App.Vector(0, torus.MajorRadius + extension / 2, 0)
    ellipse = Part.Ellipse(centre + App.Vector(0, torus.MinorRadius + extension / 2, 0),
                           centre + App.Vector(torus.MinorRadius, 0, 0), centre)
    section = Part.Face(Part.Wire(ellipse.toShape()))
    return section.revolve(torus.Center, axis, 360)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--extension', type=float, default=1.5, choices=(1.5, 2.5))
    args = parser.parse_args()
    args.output.mkdir()
    headless = args.output / 'headless.FCStd'
    candidate = args.output / 'candidate.FCStd'
    doc = App.openDocument(str(args.base.resolve()))
    names = {'SpeakerOuterLipLeft': -1, 'SpeakerOuterLipRight': 1}
    try:
        for name, side in names.items():
            previous = doc.getObject(name).Shape
            doc.getObject(name).Shape = make_lip(previous, side, args.extension)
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
                raise ValueError(f'Invalid saved lip: {name}')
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
                                ('SpeakerLipTrim', 'SpeakerSurround', 'PerforatedSpeakerFlange', 'SpeakerBarrel')}:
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
                extension_radial_mm=args.extension, parts=parts)
    (args.output / 'candidate-check.json').write_text(json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    main()
