"""Lower the rear section of the saved brow deck with a planar cut."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--depth', type=float, choices=(2, 3), default=2)
    args = parser.parse_args()
    args.out.mkdir()
    raw = args.out / 'headless.FCStd'
    saved = args.out / 'candidate.FCStd'

    # Retain the forward lip and slope down toward the rear of the deck.
    profile = [(-25, 253.2), (7, 253.2-args.depth), (40, 253.2-args.depth),
               (40, 280), (-25, 280)]
    points = [App.Vector(-125, y, z) for y, z in profile]
    cutter = Part.Face(Part.makePolygon([*points, points[0]])).extrude(App.Vector(250, 0, 0))

    document = App.openDocument(str(args.base.resolve()))
    obj = document.ProjectingBrow
    before = obj.Shape
    peers = [other.Name for other in document.Objects if other.Name != obj.Name
             and hasattr(other, 'Shape') and not other.Shape.isNull()
             and before.BoundBox.intersect(other.Shape.BoundBox)
             and before.distToShape(other.Shape)[0] < 1e-6]
    try:
        obj.Shape = before.cut(cutter)
        document.recompute()
        document.saveAs(str(raw.resolve()))
    finally:
        App.closeDocument(document.Name)
    preserve_unmodified_breps(args.base, raw, {'ProjectingBrow'})
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(raw), '--appearance', str(args.base),
                    '--output', str(saved), '--report', str(args.out / 'display.json')],
                   check=True)
    base = App.openDocument(str(args.base.resolve()))
    candidate = App.openDocument(str(saved.resolve()))
    try:
        old = base.ProjectingBrow.Shape
        new = candidate.ProjectingBrow.Shape
        if not new.isValid() or not new.isClosed() or len(new.Solids) != 1:
            raise ValueError('Saved brow is invalid')
        contacts = []
        for name in peers:
            peer = candidate.getObject(name).Shape
            contacts.append({
                'object': name, 'gap_mm': new.distToShape(peer)[0],
                'baseline_overlap_mm3': old.common(peer).Volume,
                'overlap_mm3': new.common(peer).Volume,
            })
        report = dict(fcstd_sha256=digest(saved), baseline_fcstd_sha256=digest(args.base),
                      profile_yz_mm=profile, removed_mm3=old.Volume-new.Volume,
                      baseline_errors=advanced_errors(old), errors=advanced_errors(new),
                      contacts=contacts)
        (args.out / 'candidate-check.json').write_text(json.dumps(report, indent=2)+'\n')
    finally:
        App.closeDocument(candidate.Name)
        App.closeDocument(base.Name)


if __name__ == '__main__':
    main()
