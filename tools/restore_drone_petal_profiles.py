"""Restore selected saved nozzle leaf profiles for fixed-camera comparison."""
import argparse
import json
from pathlib import Path
import re

import FreeCAD as App

from experiment_drone_petal_axial import digest, signature


PETAL_NAME = re.compile(r'NozzlePetal(?:Inset|Ridge|EdgeRail|Guide|EndHem|Hinge)?(\d+)(?:_\d+)?')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--keep-baseline', type=int, nargs='*', choices=range(12), default=[])
    parser.add_argument('--fuse-leaf', type=int, nargs='*', choices=range(12), default=[],
                        help='Fuse overlapping solids within the body of selected leaves')
    args = parser.parse_args()
    retained = set(args.keep_baseline)
    fused = set(args.fuse_leaf)
    if retained != {(4-index) % 12 for index in retained}:
        parser.error('retained leaf profiles must mirror about the nozzle centerplane')
    if fused & retained or fused != {(4-index) % 12 for index in fused}:
        parser.error('fused leaves must be restored and mirror about the nozzle centerplane')
    args.output.mkdir(parents=True)
    baseline = App.openDocument(str(args.baseline.resolve()))
    reference = App.openDocument(str(args.reference.resolve()))
    expected, changed = {}, []
    try:
        for obj in baseline.Objects:
            if not hasattr(obj, 'Shape') or obj.Shape.isNull():
                continue
            match = PETAL_NAME.fullmatch(obj.Name)
            if match and int(match[1]) not in retained:
                old = reference.getObject(obj.Name)
                if old is None or not old.Shape.isValid() or not old.Shape.isClosed() or not old.Shape.Solids:
                    raise ValueError(f'Invalid source shape for {obj.Name}')
                shape = old.Shape.copy()
                if obj.Name == f'NozzlePetal{match[1]}' and int(match[1]) in fused:
                    solids = shape.Solids
                    shape = solids[0].fuse(solids[1:]).removeSplitter()
                    shape.check(True)
                    if not shape.isValid() or not shape.isClosed():
                        raise ValueError(f'Invalid fused body for {obj.Name}')
                obj.Shape = shape
                changed.append(obj.Name)
            expected[obj.Name] = signature(obj.Shape)
        baseline.recompute()
        model = args.output/'candidate.FCStd'
        baseline.saveAs(str(model.resolve()))
    finally:
        App.closeDocument(reference.Name)
        App.closeDocument(baseline.Name)
    saved = App.openDocument(str(model.resolve()))
    try:
        for name, shape_signature in expected.items():
            if signature(saved.getObject(name).Shape) != shape_signature:
                raise ValueError(f'Saved shape differs for {name}')
    finally:
        App.closeDocument(saved.Name)

    report = {'baseline_fcstd_sha256': digest(args.baseline),
              'reference_geometry_fcstd_sha256': digest(args.reference),
              'fcstd_sha256': digest(model), 'changed_objects': sorted(changed),
              'retained_baseline_leaf_indices': sorted(retained),
              'fused_leaf_indices': sorted(fused),
              'saved_shape_signatures_matched': len(expected)}
    (args.output/'candidate-check.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
