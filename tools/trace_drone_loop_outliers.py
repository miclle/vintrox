"""Identify ray intersections at loop observations exceeding the 5% tolerance."""
import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose_drone_petal_occlusion import digest, observation_rays, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--work-dir', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    candidate = args.candidate
    work = args.work_dir
    report_path = work / 'visible-loop-edges.json'
    report = json.loads(report_path.read_text())
    mesh = json.loads((work / 'meshes.json').read_text())
    cameras_path = candidate / 'video-comparison/cameras.json'
    cameras = json.loads(cameras_path.read_text())
    if mesh['fcstd_sha256'] != report['fcstd_sha256'] or mesh['fcstd_sha256'] != digest(candidate / 'candidate.FCStd'):
        raise ValueError('The meshes and loop measurements must match the saved FCStd')
    if digest(cameras_path) != report['camera_config_sha256']:
        raise ValueError('The cameras must match those used for the loop measurements')

    camera = bpy.data.objects.new('LoopCamera', bpy.data.cameras.new('LoopCamera'))
    rays, points = [], []
    for view in report['views']:
        measurement = next(row for row in view['measurements'] if row['model'] == 'candidate')
        threshold = .05 * view['projected_screen_horizontal_span_px']
        name = f"video-{view['source_frame'] // 30:02d}"
        target = 'UnderbodyLoop1' if view['side'] == 1 else 'UnderbodyLoop0'
        for xy, error in zip(view['reference_px'], measurement['distance_px'], strict=True):
            if error > threshold:
                rays.extend(observation_rays(camera, bpy.context.scene, cameras,
                                             [{'view': name, 'reference_px': [xy]}]))
                points.append(dict(view=name, loop=target, reference_px=xy,
                                   error_px=error, tolerance_px=threshold))

    for record, hits in zip(points, trace(mesh, rays), strict=True):
        first = min(hits) if hits else None
        loop_depth = next((depth for depth, name in hits if name == record['loop']), None)
        record['first_object'] = first[1] if first else None
        record['intersects_loop'] = loop_depth is not None
        record['loop_behind_first_hit_mm'] = loop_depth - first[0] if loop_depth is not None else None

    result = dict(fcstd_sha256=mesh['fcstd_sha256'], camera_config_sha256=digest(cameras_path),
                  fit_sha256=report['fit_sha256'], records=points)
    (work / 'loop-outlier-rays.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
