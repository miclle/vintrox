"""Check which saved CAD surface is visible at held-out still texture tracks."""
import argparse
import json
import math
from pathlib import Path
from statistics import median
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose_drone_petal_occlusion import digest, observation_rays, trace


def sampled_views(track, still, anchor, size):
    observations = track['observations']
    center = Vector(anchor['target_mm'])
    offset = Vector(anchor['eye_mm']) - center
    for frame, u, v in (observations[0], observations[len(observations) // 2], observations[-1]):
        angle = math.radians(-1.2 * (frame - anchor['source_frame']))
        eye = center + Matrix.Rotation(angle, 3, 'Z') @ offset
        yield frame, dict(anchor, eye_mm=list(eye), resolution=size), (u, v)
    yield still['name'], still, track['uv']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('registration', 'orbit', 'model', 'meshes', 'output'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    registration = json.loads(args.registration.read_bytes())
    still = registration['camera']
    anchors = {'still-03': 240, 'still-04': 150, 'still-05': 60}
    if still['name'] not in anchors:
        raise ValueError(f"Unsupported texture registration: {still['name']}")
    orbit_hash = digest(args.orbit)
    if orbit_hash != registration['orbit_sha256']:
        raise ValueError('Orbit cameras differ from those used for texture registration')
    orbit = json.loads(args.orbit.read_bytes())
    anchor = next(view for view in orbit['views'] if view['source_frame'] == anchors[still['name']])
    mesh = json.loads(args.meshes.read_bytes())
    model_hash = digest(args.model)
    if mesh['fcstd_sha256'] != model_hash:
        raise ValueError('Saved mesh and model hashes differ')

    camera = bpy.data.objects.new('RayCamera', bpy.data.cameras.new('RayCamera'))
    scene = bpy.context.scene
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    rays, tags, samples = [], [], {}
    for index, (track, train, error) in enumerate(zip(
            registration['tracks'], registration['train'], registration['diagnostic_error'], strict=True)):
        if train or error > 2 or track['video_rms'] > 1:
            continue
        samples[index] = {'still_px': track['uv'], 'hits': []}
        for frame, pose, (u, v) in sampled_views(track, still, anchor, orbit['resolution']):
            config = dict(resolution=pose['resolution'], views=[pose])
            # The registration uses continuous projection coordinates. The ray helper
            # expects a pixel index and adds half a pixel before projection.
            observation = dict(view=pose['name'], reference_px=[[u - .5, v - .5]])
            rays.extend(observation_rays(camera, scene, config, [observation]))
            tags.append((index, frame))

    for (index, frame), (_, _, eye, direction), hits in zip(tags, rays, trace(mesh, rays), strict=True):
        part, residual = None, None
        if hits:
            distance, part = min(hits)
            source = Vector(registration['tracks'][index]['xyz'])
            residual = round(distance - (source - eye).dot(direction), 3)
        samples[index]['hits'].append(dict(view=frame, first_part=part, depth_residual_mm=residual))

    consistent = 0
    for sample in samples.values():
        parts = {hit['first_part'] for hit in sample['hits']}
        if len(parts) == 1 and None not in parts:
            consistent += 1
            sample['median_depth_residual_mm'] = median(hit['depth_residual_mm'] for hit in sample['hits'])
    report = dict(fcstd_sha256=model_hash, meshes_sha256=digest(args.meshes),
                  registration_sha256=digest(args.registration), orbit_sha256=orbit_hash,
                  selected=len(samples), same_part_in_four_views=consistent, tracks=samples)
    args.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
