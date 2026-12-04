"""Screen a root-preserving axial change against archived petal terminal marks."""
import hashlib
import json
import sys
from pathlib import Path

import FreeCAD as App
import numpy as np

from fit_drone_lower_pod_outline import project
from measure_drone_pod_petal_spacing import MARKS, terminal_curve

package = Path(sys.argv[1])
output = Path(sys.argv[2])
model = package / 'candidate.FCStd'
camera_path = package / 'video-comparison/cameras.json'
cameras = json.loads(camera_path.read_text())
document = App.openDocument(str(model.resolve()))
try:
    samples = []
    for frame, (side, pixels) in MARKS.items():
        points, _ = terminal_curve(document, side, 14)
        suffix = '_1' if side < 0 else '_001'
        placement = document.getObject('LowerPodRim' + suffix).Shape.Placement
        local = np.array([list(placement.inverse().multVec(App.Vector(*point))) for point in points])
        samples.append((frame, side, pixels, placement, local))
    scores = []
    for scale in (1, .975, .95, .925, .9):
        rows = []
        for frame, side, pixels, placement, local in samples:
            changed = local.copy()
            changed[:, 2] = 36 + (changed[:, 2]-36)*scale
            moved = np.array([list(placement.multVec(App.Vector(*point))) for point in changed])
            projected = project(moved, frame, cameras)
            sequences = [projected[(index - np.arange(len(pixels))) % len(projected)]
                         for index in range(len(projected))]
            nearest = min(sequences, key=lambda seq: float(np.sum((seq-pixels)**2)))
            distances = np.linalg.norm(nearest - pixels, axis=1)
            rows.append(dict(frame=frame, side=side, reference_px=pixels,
                             projected_px=nearest.round(3).tolist(), distance_px=distances.round(3).tolist(),
                             rms_px=float(np.sqrt(np.mean(distances**2)))))
        all_distances = np.concatenate([row['distance_px'] for row in rows])
        scores.append(dict(scale=scale, views=rows, rms_px=float(np.sqrt(np.mean(all_distances**2))),
                           max_px=float(max(all_distances))))
finally:
    App.closeDocument(document.Name)
result = dict(fcstd_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
              camera_sha256=hashlib.sha256(camera_path.read_bytes()).hexdigest(),
              station_mm=36, scores=scores)
output.write_text(json.dumps(result, indent=2)+'\n')
print([(r['scale'],r['rms_px'],r['max_px'],[round(v['rms_px'],2) for v in r['views']]) for r in scores])
