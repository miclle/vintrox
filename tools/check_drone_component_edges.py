"""Recompute the published component distances using the saved CAD and rebuilt ID images."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

from compare_drone_visible_wing_edges import digest
from study_drone_source_registration import initial_pose
from study_drone_still_focal import project


def belongs(name, component):
    if component == 'brow':
        return name in ('ProjectingBrow', 'BrowUnderside')
    if component == 'liner':
        return name == 'BrowUnderside'
    if component == 'petal':
        return name.startswith('NozzlePetal')
    if component in ('wing Left', 'wing Right'):
        return name.startswith('Wing') and component.split()[1] in name
    raise ValueError(f'Unknown component {component}')


def check_view(rows, image, objects, screen_width):
    rgba = np.asarray(Image.open(image).convert('RGBA'))
    colors = cKDTree([obj['rgb'] for obj in objects])
    distance, index = colors.query(rgba[:, :, :3].reshape(-1, 3))
    opaque = (rgba[:, :, 3] > 127) & (distance.reshape(rgba.shape[:2]) < 6)
    for row in rows:
        component = row['component']
        family = np.array([belongs(obj['name'], component) for obj in objects])
        mask = opaque & family[index].reshape(opaque.shape)
        edges = mask ^ ndimage.binary_erosion(mask)
        yy, xx = np.nonzero(edges)
        observed = np.array(row['reference_px'])
        measured, _ = cKDTree(np.column_stack([xx, yy])).query(observed)
        nearest = np.array(row['nearest_visible_edge_px'])
        # Tied nearest pixels can differ; the published witness must also be an edge.
        valid = (
            edges[nearest[:, 1], nearest[:, 0]].all()
            and np.allclose(np.linalg.norm(observed - nearest, axis=1), measured, rtol=0, atol=1e-9)
            and np.allclose(measured, row['distance_px'], rtol=0, atol=1e-9)
            and np.isclose(np.sqrt(np.mean(measured**2)), row['rms_px'], rtol=0, atol=1e-9)
            and np.isclose(screen_width, row['projected_screen_width_px'], rtol=0, atol=1e-8)
            and np.isclose(measured.max() / screen_width, row['max_screen_fraction'], rtol=0, atol=1e-9)
        )
        if not valid:
            raise ValueError(f'{row["view"]} {component} does not reproduce the published measurement')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--work-dir', type=Path, required=True,
                        help='Directory containing meshes.json, video-ids and stills-ids')
    args = parser.parse_args()
    package, work = args.package, args.work_dir
    report = json.loads((package / 'visible-components.json').read_text())
    model_hash = digest(package / 'candidate.FCStd')
    mesh_path = work / 'meshes.json'
    if report['fcstd_sha256'] != model_hash or digest(mesh_path) != report['mesh_sha256']:
        raise ValueError('Model or mesh differs from the published component report')
    mesh = json.loads(mesh_path.read_bytes())
    if mesh['fcstd_sha256'] != model_hash:
        raise ValueError('Mesh is bound to a different model')
    screen = np.array(next(obj['vertices'] for obj in mesh['objects'] if obj['name'] == 'ScreenPanel210x160x2'))
    del mesh

    views = defaultdict(list)
    for row in report['views']:
        views[row['view']].append(row)
    for group in ('video', 'stills'):
        camera_path = package / f'{group}-comparison/cameras.json'
        cameras = json.loads(camera_path.read_text())
        camera_hash = digest(camera_path)
        folder = work / f'{group}-ids'
        manifest = json.loads((folder / 'object-id-manifest.json').read_text())
        if manifest['fcstd_sha256'] != model_hash or manifest['camera_config_sha256'] != camera_hash:
            raise ValueError(f'Wrong model or cameras for {group} ID images')
        images = {item['view']: item for item in manifest['images']}
        for pose in cameras['views']:
            name = pose['name']
            rows = views.pop(name, [])
            if not rows:
                continue
            entry = images[name]
            image = folder / entry['path']
            if digest(image) != entry['sha256'] or any(row['camera_sha256'] != camera_hash for row in rows):
                raise ValueError(f'Invalid ID image or camera binding for {name}')
            size = pose.get('resolution', cameras['resolution'])
            focal = pose['lens_mm'] / pose['sensor_width_mm'] * size[0]
            projected = project(screen, initial_pose(pose), focal, size)
            check_view(rows, image, manifest['objects'], np.ptp(projected[:, 0]))
    if views:
        raise ValueError(f'No camera for published views {list(views)}')
    counts = [len(row['reference_px']) for row in report['views']]
    print(f'Checked {sum(counts)} reference points in {len(counts)} component observations.')


if __name__ == '__main__':
    main()
