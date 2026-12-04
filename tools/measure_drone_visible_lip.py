"""Measure the archived side-ring marks against separately visible saved parts."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree

from study_drone_source_registration import initial_pose
from study_drone_still_focal import project


def digest(path: Path) -> str:
    """Compute an input artifact hash."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('cameras', 'ids', 'meshes', 'annotations', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    cameras = json.loads(args.cameras.read_text())
    manifest_path = args.ids / 'object-id-manifest.json'
    ids = json.loads(manifest_path.read_text())
    mesh = json.loads(args.meshes.read_text())
    if digest(args.cameras) != ids['camera_config_sha256'] or mesh['fcstd_sha256'] != ids['fcstd_sha256']:
        raise ValueError('Inconsistent camera or saved geometry binding')
    screen = next(np.asarray(item['vertices']) for item in mesh['objects']
                  if item['name'] == 'ScreenPanel210x160x2')
    palette = np.asarray([item['rgb'] for item in ids['objects']])
    parts = [item['name'] for item in ids['objects']]
    tree = cKDTree(palette)
    rows = []
    for row in json.loads(args.annotations.read_text())['observations']:
        camera = next(item for item in cameras['views'] if item['source_frame'] == row['source_frame'])
        image = next(item for item in ids['images'] if item['view'] == camera['name'])
        path = args.ids / image['path']
        if digest(path) != image['sha256']:
            raise ValueError(f'Invalid object-ID image: {path}')
        rgba = np.asarray(Image.open(path).convert('RGBA'))
        size = camera.get('resolution', cameras['resolution'])
        focal = camera['lens_mm'] * size[0] / camera['sensor_width_mm']
        width = float(np.ptp(project(screen, initial_pose(camera), focal, size)[:, 0]))
        xy = np.asarray(row['reference_px'])
        names = ['SpeakerOuterLip', 'SpeakerLipTrim', 'SpeakerSurround', 'PerforatedSpeakerFlange']
        side = 'Left' if row['side'] == -1 else 'Right'
        samples = rgba[xy[:, 1], xy[:, 0]]
        distances, owners = tree.query(samples[:, :3])
        observation = dict(view=camera['name'], source_frame=row['source_frame'], side=side,
                           screen_width_px=width, reference_px=xy.tolist(),
                           owners=[parts[i] if d < 6 and alpha > 127 else None
                                   for i, d, alpha in zip(owners, distances, samples[:, 3])],
                           image_sha256=image['sha256'], objects={})
        for prefix in names:
            name = prefix + side
            mask = (rgba[:, :, 3] > 127) & np.all(rgba[:, :, :3] == palette[parts.index(name)], axis=2)
            y, x = np.nonzero(mask ^ binary_erosion(mask))
            if not len(x):
                continue
            pixels = np.column_stack((x, y))
            distances, nearest = cKDTree(pixels).query(xy)
            observation['objects'][name] = dict(distance_px=distances.tolist(),
                                                nearest_px=pixels[nearest].tolist(),
                                                max_screen_fraction=float(distances.max() / width))
        rows.append(observation)
    report = dict(fcstd_sha256=ids['fcstd_sha256'], camera_sha256=digest(args.cameras),
                  source_annotations_sha256=digest(args.annotations),
                  id_manifest_sha256=digest(manifest_path), views=rows)
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
