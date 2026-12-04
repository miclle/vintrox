"""Shorten the small-pod petal ends downstream of the mounting ring."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import FreeCAD as App
import Part

from experiment_drone_lowerpod_chassis_combo import preserve_unmodified_breps
from experiment_drone_petal_axial import advanced_errors, digest


def shorten(shape: Part.Shape, scale: float, station: float) -> Part.Shape:
    """Apply the same axial shortening to the leaves and attached trim."""
    placement = shape.Placement
    local = shape.copy()
    local.Placement = App.Placement()
    upstream = Part.makeBox(100, 100, station + 1, App.Vector(-50, -50, -1))
    matrix = App.Matrix()
    matrix.A33 = scale
    matrix.A34 = station * (1 - scale)
    distal = local.cut(upstream).transformGeometry(matrix)
    root = local.common(upstream)
    candidate = root.fuse(distal).removeSplitter() if root.Solids else distal
    candidate.Placement = placement.multiply(candidate.Placement)
    return candidate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--scale', type=float, default=.925)
    args = parser.parse_args()
    args.output.mkdir()
    headless = args.output / 'headless.FCStd'
    model = args.output / 'candidate.FCStd'
    station = 37
    document = App.openDocument(str(args.base.resolve()))
    names = []
    try:
        for obj in document.Objects:
            if not obj.Name.startswith(('LowerPodRib', 'LowerPodPetalRidge', 'LowerPodEdgeRail')):
                continue
            candidate = shorten(obj.Shape, args.scale, station)
            if (not candidate.isValid() or not candidate.isClosed()
                    or len(candidate.Solids) != len(obj.Shape.Solids)):
                raise ValueError(f'Invalid shortened solid: {obj.Name}')
            obj.Shape = candidate
            names.append(obj.Name)
        if len(names) != 112:
            raise ValueError(f'Expected 112 petal objects, found {len(names)}')
        document.recompute()
        document.saveAs(str(headless.resolve()))
    finally:
        App.closeDocument(document.Name)

    preserve_unmodified_breps(args.base, headless, set(names))
    subprocess.run([sys.executable, 'tools/restore_candidate_display.py',
                    '--model', str(headless), '--appearance', str(args.base),
                    '--output', str(model), '--report', str(args.output/'display.json')],
                   check=True)
    baseline = App.openDocument(str(args.base.resolve()))
    saved = App.openDocument(str(model.resolve()))
    try:
        results = []
        for name in names:
            before = baseline.getObject(name).Shape
            after = saved.getObject(name).Shape
            if (not after.isValid() or not after.isClosed()
                    or len(after.Solids) != len(before.Solids)):
                raise ValueError(f'Invalid saved object: {name}')
            new_errors = sorted(set(advanced_errors(after)) - set(advanced_errors(before)))
            results.append(dict(name=name, new_advanced_errors=new_errors,
                                baseline_volume_mm3=before.Volume, saved_volume_mm3=after.Volume))
    finally:
        App.closeDocument(saved.Name)
        App.closeDocument(baseline.Name)

    result = dict(fcstd_sha256=digest(model), baseline_fcstd_sha256=digest(args.base),
                  station_mm=station, scale=args.scale, entities=results)
    (args.output/'candidate-check.json').write_text(json.dumps(result, indent=2)+'\n')
    print('Advanced check regressions:', sum(bool(r['new_advanced_errors']) for r in results))


if __name__ == '__main__':
    main()
