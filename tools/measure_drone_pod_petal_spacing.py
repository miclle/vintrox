"""Measure visible small-pod petal intervals using the saved CAD terminal plane."""
import argparse
import hashlib
import json
from pathlib import Path

import FreeCAD as App
import numpy as np
from scipy.spatial import cKDTree

from fit_drone_lower_pod_outline import project


# Midpoints of consecutive terminal edges on the camera-facing arc, in video pixels.
MARKS = {
    30: (-1, [(538, 750), (558, 747), (578, 750), (593, 760)]),
    60: (-1, [(681, 742), (689, 730), (704, 722), (722, 716)]),
    180: (1, [(209, 719), (225, 719), (243, 724), (257, 733)]),
    210: (1, [(366, 758), (381, 751), (400, 747), (418, 751)]),
}


def terminal_curve(doc, side, count):
    centers = {}
    for obj in doc.Objects:
        if not obj.Name.startswith('LowerPodRib') or f'{side:+}_' not in obj.Label:
            continue
        local = obj.Shape.copy()
        placement = local.Placement
        local.Placement = App.Placement()
        # On the folded leaf the final four corners share a plane. Older
        # trimmed leaves have a slightly inclined terminal face.
        highest = max(vertex.Point.z for vertex in local.Vertexes)
        tolerance = .002 if count == 14 else .12
        end_vertices = [vertex for vertex in local.Vertexes
                        if vertex.Point.z >= highest - tolerance]
        if len(end_vertices) != 4:
            # Trimmed leaves can have extra vertices near the end plane.
            terminal_faces = [face for face in local.Faces
                              if face.findPlane(1e-6) is not None
                              and face.normalAt(0, 0).z > .9]
            if terminal_faces:
                terminal = max(terminal_faces, key=lambda face: face.CenterOfMass.z)
                end_vertices = terminal.Vertexes
        ends = [list(placement.multVec(vertex.Point)) for vertex in end_vertices]
        if len(ends) != 4:
            raise ValueError(f'expected four terminal corners on {obj.Name}')
        centers[int(obj.Label.split('·')[-1])] = np.mean(ends, axis=0)
    if sorted(centers) != list(range(1, count + 1)):
        raise ValueError(f'unexpected leaf numbering on side {side}')
    points = np.array([centers[i] for i in sorted(centers)])
    angle = np.deg2rad(np.arange(count) * (360 / count))
    basis = np.column_stack([np.ones(count), np.cos(angle), np.sin(angle)])
    coefficients = np.linalg.lstsq(basis, points, rcond=None)[0]
    if np.max(np.linalg.norm(basis @ coefficients - points, axis=1)) > .01:
        raise ValueError('terminal centers depart from their fitted ring')
    samples = np.deg2rad(np.arange(3600) / 10)
    return points, np.column_stack([np.ones(len(samples)), np.cos(samples), np.sin(samples)]) @ coefficients


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    model = args.package / 'candidate.FCStd'
    camera_path = args.package / 'video-comparison/cameras.json'
    cameras = json.loads(camera_path.read_text())
    manifest = json.loads((args.package / 'concept-manifest.json').read_text())
    doc = App.openDocument(str(model.resolve()))
    try:
        count = manifest.get('lower_pod_petals_per_side')
        if count is None:
            count = sum(obj.Name.startswith('LowerPodRib') for obj in doc.Objects) // 2
        curves = {side: terminal_curve(doc, side, count) for side in (-1, 1)}
    finally:
        App.closeDocument(doc.Name)
    views = []
    for frame, (side, pixels) in MARKS.items():
        centers, curve = curves[side]
        projected = project(curve, frame, cameras)
        center_px = project(centers, frame, cameras)
        indices_in_arc = np.arange(len(pixels))
        sequences = [center_px[(start - indices_in_arc) % count] for start in range(count)]
        nearest = min(sequences, key=lambda points: np.sum((points - pixels) ** 2))
        errors = np.linalg.norm(nearest - pixels, axis=1)
        distances, indices = cKDTree(projected).query(pixels)
        angles = indices / 10
        intervals = np.abs((np.diff(angles) + 180) % 360 - 180)
        views.append(dict(frame=frame, side=side, pixels=pixels, angles_deg=angles.tolist(),
                          intervals_deg=intervals.round(1).tolist(),
                          terminal_center_errors_px=errors.round(3).tolist(),
                          distances_to_projected_ring_px=distances.round(2).tolist()))
    report = dict(fcstd_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
                  cameras_sha256=hashlib.sha256(camera_path.read_bytes()).hexdigest(),
                  reference_video_sha256=cameras['reference_video_sha256'],
                  views=views)
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
