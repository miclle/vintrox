"""Compare stable reference points with saved side ring and adjacent surfaces."""
import argparse
import hashlib
import json
from pathlib import Path

import FreeCAD as App
import Part


def digest(path: Path) -> str:
    """Compute an input artifact hash."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('model', 'depth', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--side', choices=('Left', 'Right'), required=True)
    args = parser.parse_args()
    records = json.loads(args.depth.read_text())['records']
    doc = App.openDocument(str(args.model.resolve()))
    try:
        names = [prefix + args.side for prefix in
                 ('SpeakerOuterLip', 'SpeakerLipTrim', 'SpeakerSurround',
                  'SpeakerVisualCone', 'PerforatedSpeakerFlange',
                  'WingEdge', 'WingInnerPaint', 'WingRaisedFace')]
        parts = {name: Part.makeShell(doc.getObject(name).Shape.Faces) for name in names}
        data = []
        for item in records:
            windows = [row for row in item['windows'].values()
                       if row and row['joint']['correlation'] >= .6
                       and not row['joint']['at_search_bound']
                       and abs(row['earlier']['depth_mm'] - row['later']['depth_mm']) <= 5]
            axial = [row['joint']['depth_mm'] for row in windows]
            if len(axial) < 2 or max(axial) - min(axial) > 5:
                continue
            sample = max(windows, key=lambda row: row['joint']['correlation'])
            point = Part.Vertex(App.Vector(*sample['point_mm']))
            ordered = sorted((solid.distToShape(point)[0], name)
                             for name, solid in parts.items())
            data.append(dict(reference_px=item['reference_px'], point_mm=sample['point_mm'],
                             windows=len(windows), surface_distances_mm={name: dist for dist, name in ordered}))
    finally:
        App.closeDocument(doc.Name)
    args.output.write_text(json.dumps(dict(fcstd_sha256=digest(args.model),
                                          reference_depth_sha256=digest(args.depth),
                                          side=args.side, records=data), indent=2) + '\n')


if __name__ == '__main__':
    main()
