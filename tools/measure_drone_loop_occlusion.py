"""Trace all pixel centers within the screen-width tolerance of loop outliers."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose_drone_petal_occlusion import digest, observation_rays, trace


def measure(mesh, cameras, outliers):
    camera = bpy.data.objects.new('LoopCamera', bpy.data.cameras.new('LoopCamera'))
    rays, groups = [], []
    for mark in outliers:
        x, y = mark['reference_px']
        tolerance = mark['tolerance_px']
        limit = math.floor(tolerance)
        pixels = [[x + dx, y + dy]
                  for dy in range(-limit, limit + 1)
                  for dx in range(-limit, limit + 1)
                  if dx * dx + dy * dy <= tolerance * tolerance]
        start = len(rays)
        rays.extend(observation_rays(camera, bpy.context.scene, cameras,
                                     [dict(view=mark['view'], reference_px=pixels)]))
        groups.append((mark, pixels, start))

    intersections = trace(mesh, rays)
    rows = []
    for mark, pixels, start in groups:
        stacks = Counter()
        for hits in intersections[start:start + len(pixels)]:
            names = [name for _, name in sorted(hits)]
            if mark['loop'] in names:
                stacks[tuple(names[:names.index(mark['loop'])])] += 1
        center_hits = sorted(intersections[start + pixels.index(mark['reference_px'])])
        if (center_hits[0][1] if center_hits else None) != mark['first_object']:
            raise ValueError(f"Center ray differs from archived result at {mark['reference_px']}")
        rows.append(dict(view=mark['view'], reference_px=mark['reference_px'],
                         tolerance_px=mark['tolerance_px'], loop=mark['loop'],
                         tested_pixel_centers=len(pixels), hit_target=sum(stacks.values()),
                         unobstructed=stacks[()], center_hits=[dict(name=n, depth_mm=d) for d,n in center_hits],
                         objects_before_loop=[dict(names=list(names), pixels=count)
                                              for names, count in stacks.most_common()]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['package', 'meshes', 'output']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    mesh = json.loads(args.meshes.read_bytes())
    camera_path = args.package / 'video-comparison/cameras.json'
    outlier_path = args.package / 'loop-outlier-rays.json'
    marks = json.loads(outlier_path.read_bytes())
    if digest(args.package / 'candidate.FCStd') != mesh['fcstd_sha256'] or mesh['fcstd_sha256'] != marks['fcstd_sha256']:
        raise ValueError('Model, meshes and outliers must refer to one saved FCStd')
    if digest(camera_path) != marks['camera_config_sha256']:
        raise ValueError('Cameras differ from the outlier report')
    rows = measure(mesh, json.loads(camera_path.read_bytes()), marks['records'])
    result = dict(fcstd_sha256=marks['fcstd_sha256'], mesh_sha256=digest(args.meshes),
                  camera_sha256=digest(camera_path), outliers_sha256=digest(outlier_path),
                  method='All pixel centers in each tolerance disk. Each opaque visible object including supports is tested once per ray. Distances in mm from the camera.',
                  records=rows)
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
