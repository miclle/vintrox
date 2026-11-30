"""Measure tracked reference hem pixels against the visible CAD petal boundary.

Run inside Blender with numpy and scipy. Supply the complete mesh export, the
matching FCStd, the frozen video cameras, and a path for the measured records.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from diagnose_drone_petal_occlusion import observation_rays


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def surface_tree(objects):
    vertices, triangles, owners = [], [], []
    for obj in objects:
        offset = len(vertices)
        vertices.extend(obj['vertices'])
        triangles.extend((a + offset, b + offset, c + offset) for a, b, c in obj['faces'])
        owners.extend([obj['name']] * len(obj['faces']))
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True), owners


def measure():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('model', 'mesh', 'cameras', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    mesh = read(args.mesh)
    model_hash = hashlib.sha256(args.model.read_bytes()).hexdigest()
    if mesh['fcstd_sha256'] != model_hash:
        raise ValueError('Saved model and mesh hash differ')
    tracks = read(Path(__file__).with_name('tracks.json'))
    config = read(args.cameras)
    pose = next(p for p in config['views'] if p['source_frame'] == 60)
    eye = np.array(pose['eye_mm'])
    target = np.array(pose['target_mm'])
    excluded = ('SupportShaft', 'SupportFoot', 'SupportSocket', 'CentralSupportSeat')
    tree, owners = surface_tree(obj for obj in mesh['objects'] if not obj['name'].startswith(excluded))
    camera = bpy.data.objects.new('FoldCamera', bpy.data.cameras.new('FoldCamera'))
    scene = bpy.context.scene
    records = []
    for frame in (48, 52, 56, 60, 64, 68, 72):
        angle = math.radians(-1.2 * (frame - 60))
        cos, sin = math.cos(angle), math.sin(angle)
        rotation = np.array([[cos, -sin, 0], [sin, cos, 0], [0, 0, 1]])
        view = dict(pose, name=str(frame), eye_mm=(target + rotation @ (eye - target)).tolist())
        observed = [(track['anchor'], track['track'][str(frame)]) for track in tracks
                    if str(frame) in track['track']]
        points = np.array([xy for _, xy in observed])
        lower, upper = points.min(axis=0) - 26, points.max(axis=0) + 26
        width, height = upper - lower + 1
        raster = [[lower[0] + x, lower[1] + y] for y in range(height) for x in range(width)]
        rays = observation_rays(camera, scene, dict(config, views=[view]),
                                [dict(view=str(frame), reference_px=raster)])
        pixels = []
        for _, _, origin, direction in rays:
            _, _, index, _ = tree.ray_cast(origin, direction)
            pixels.append(owners[index] if index is not None else '')
        mask = np.array([name.startswith('NozzlePetal') for name in pixels]).reshape(height, width)
        edges = mask ^ binary_erosion(mask)
        edges[[0, -1], :] = False
        edges[:, [0, -1]] = False
        y, x = np.nonzero(edges)
        coords = np.column_stack((x, y)) + lower
        distances, indices = cKDTree(coords).query(points)
        for (anchor, xy), distance, index in zip(observed, distances, indices, strict=True):
            x, y = coords[index] - lower
            if distance >= 26:
                raise ValueError('Search reached the edge of the diagnostic crop')
            records.append(dict(frame=frame, anchor=anchor, xy=xy, edge=coords[index].tolist(),
                                part=pixels[y * width + x], distance_px=float(distance)))
    result = dict(fcstd_sha256=model_hash, camera_sha256=hashlib.sha256(args.cameras.read_bytes()).hexdigest(),
                  records=records)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    measure()
