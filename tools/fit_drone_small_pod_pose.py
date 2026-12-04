"""Fit mirrored small-pod poses to fixed-camera mouth-ring observations."""
import argparse
import json
from pathlib import Path

import FreeCAD as App
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from experiment_drone_petal_axial import digest
from study_drone_source_registration import initial_pose
from study_drone_still_focal import project


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('package', 'observations', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    observations = json.loads(args.observations.read_text())['rows']
    model = args.package / 'candidate.FCStd'
    cameras, camera_hashes = {}, {}
    for group in ('video', 'stills'):
        path = args.package / f'{group}-comparison/cameras.json'
        config = json.loads(path.read_text())
        cameras.update({p['name']: (p, p.get('resolution', config['resolution']))
                        for p in config['views']})
        camera_hashes[group] = digest(path)

    document = App.openDocument(str(model.resolve()))
    rings = {}
    try:
        angles = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
        for side, suffix in [(-1, '_1'), (1, '_001')]:
            ring = document.getObject('LowerPodRim' + suffix).Shape
            pivot = np.array(document.getObject('LowerPod' + suffix).Shape.Placement.Base)
            local = ring.copy()
            local.Placement = App.Placement()
            torus = local.Faces[0].Surface
            radius = torus.MajorRadius
            points = np.array([
                list(ring.Placement.multVec(torus.Center + App.Vector(
                    radius * np.cos(angle), radius * np.sin(angle), 0)))
                for angle in angles
            ])
            rings[side] = pivot, points
    finally:
        App.closeDocument(document.Name)

    def measure(values):
        rows = []
        for item in observations:
            pose, size = cameras[item['view']]
            side = item['side']
            pivot, points = rings[side]
            rotation = Rotation.from_rotvec(values[3:] * [1, side, side], degrees=True)
            moved = rotation.apply(points - pivot) + pivot + values[:3] * [side, 1, 1]
            focal = pose['lens_mm'] * size[0] / pose['sensor_width_mm']
            projected = project(moved, initial_pose(pose), focal, size)
            distances, indices = cKDTree(projected).query(item['xy'])
            rows.append({'view': item['view'], 'side': side, 'reference_px': item['xy'],
                         'nearest_px': projected[indices].tolist(), 'distance_px': distances.tolist(),
                         'rms_px': float(np.sqrt(np.mean(distances**2)))})
        return rows

    def residual(values, mode):
        distances = [row['distance_px'] for row in measure(values)
                     if mode == 'joint' or row['view'].startswith('video-')]
        return np.r_[np.concatenate(distances), values * .55]

    baseline = measure(np.zeros(6))
    fits = {}
    bounds = ([-3, -3, -3, -5, -5, -5], [3, 3, 3, 5, 5, 5])
    for mode in ('joint', 'video'):
        fit = least_squares(residual, np.zeros(6), args=(mode,), bounds=bounds,
                            diff_step=.001, max_nfev=180)
        fits[mode] = {'offset_mm': fit.x[:3].tolist(), 'rotation_vector_deg': fit.x[3:].tolist(),
                      'baseline': baseline, 'fitted': measure(fit.x)}
    report = {'method': 'Projected torus major circles with symmetric pose adjustment',
              'observations_sha256': digest(args.observations), 'fcstd_sha256': digest(model),
              'camera_config_sha256': camera_hashes, 'script_sha256': digest(Path(__file__)),
              'fits': fits}
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
