"""Shift the middle sections of the saved small-pod shells along local Y."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import FreeCAD as App

from drone_concept import round_loft
from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest

SHELLS = ('LowerPod_1', 'LowerPod_001')
SCALE = .995


def profile(offset):
    outer = [(0, 18, 0), (10, 24, offset), (27, 28, offset), (37, 27, 0)]
    inner = [(-1, 14, 0), (10, 20, offset), (27, 24, offset), (39, 23, 0)]
    shapes = [round_loft([(z, radius * SCALE, y) for z, radius, y in stations])
              for stations in (outer, inner)]
    return shapes[0].cut(shapes[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--offset', type=float, default=3, choices=(1, 2, 3))
    args = parser.parse_args()
    args.output.mkdir()
    headless = args.output / 'headless.FCStd'
    model = args.output / 'candidate.FCStd'
    doc = App.openDocument(str(args.base.resolve()))
    try:
        for name in SHELLS:
            obj = doc.getObject(name)
            shape = profile(args.offset)
            shape.Placement = obj.Shape.Placement
            if not shape.isValid() or not shape.isClosed() or len(shape.Solids) != 1:
                raise ValueError(f'Invalid shell {name}')
            obj.Shape = shape
        doc.recompute()
        doc.saveAs(str(headless.resolve()))
    finally:
        App.closeDocument(doc.Name)
    preserve_unmodified_breps(args.base, headless, set(SHELLS))
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(headless), '--appearance', str(args.base),
                    '--output', str(model), '--report', str(args.output/'display.json')],
                   check=True)
    base = App.openDocument(str(args.base.resolve()))
    saved = App.openDocument(str(model.resolve()))
    rows = []
    try:
        for name in SHELLS:
            original, shell = base.getObject(name).Shape, saved.getObject(name).Shape
            assert shell.isValid() and shell.isClosed() and len(shell.Solids) == 1
            contacts = []
            for peer in base.Objects:
                if peer.Name == name or not hasattr(peer, 'Shape') or peer.Shape.isNull():
                    continue
                if not original.BoundBox.intersect(peer.Shape.BoundBox):
                    continue
                if original.distToShape(peer.Shape)[0] > 1e-6:
                    continue
                new_peer = saved.getObject(peer.Name).Shape
                contacts.append(dict(name=peer.Name, gap_mm=shell.distToShape(new_peer)[0],
                                     old_overlap_mm3=original.common(peer.Shape).Volume,
                                     overlap_mm3=shell.common(new_peer).Volume))
            rows.append(dict(name=name, original_mm3=original.Volume, saved_mm3=shell.Volume,
                             baseline_errors=advanced_errors(original), errors=advanced_errors(shell),
                             contacts=contacts))
    finally:
        App.closeDocument(saved.Name)
        App.closeDocument(base.Name)
    (args.output/'candidate-check.json').write_text(json.dumps(dict(
        fcstd_sha256=digest(model), baseline_fcstd_sha256=digest(args.base),
        offset_y_mm=args.offset, radius_scale=SCALE, parts=rows), indent=2)+'\n')


if __name__ == '__main__':
    main()
